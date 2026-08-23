from typing import Optional
from fastapi import APIRouter, Depends, File, Request, UploadFile, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from database.database import get_db
from schemas.product import AnalyzeResponse
from schemas.common import ErrorResponse
from services.ai_engine import (
    analyze_pdf_document,
    analyze_csv_document,
    InvalidFileError,
    AnalysisError,
    NoTextExtractedError,
)
from services.member1_adapter import validate_member1_output, Member1ValidationError
from services.product_service import upsert_product

router = APIRouter(prefix="/api/analyze", tags=["analyze"])


@router.post(
    "",
    response_model=AnalyzeResponse,
    responses={
        200: {"model": AnalyzeResponse, "description": "Analysis completed successfully"},
        400: {"model": ErrorResponse, "description": "Invalid file or request format"},
        422: {"model": ErrorResponse, "description": "Validation failed"},
        500: {"model": ErrorResponse, "description": "Internal server error"},
    },
    summary="Analyze PDF/CSV product document or ingest structured product data",
)
async def analyze_product(
    request: Request,
    file: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db),
):
    """
    Accept an uploaded PDF datasheet or CSV product catalog (multipart/form-data) from the frontend
    or structured JSON data from the AI pipeline, extract and validate it against the canonical contract,
    and persist/upsert into the SQLite database.
    """
    content_type = request.headers.get("content-type", "")

    # 1. Handle File Upload (PDF or CSV) via multipart/form-data
    if "multipart/form-data" in content_type or file is not None:
        if file is None or not file.filename:
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={
                    "error": "No file uploaded. Please upload a valid PDF or CSV document.",
                    "code": "INVALID_FILE",
                },
            )

        filename_lower = file.filename.lower()
        if not (filename_lower.endswith(".pdf") or filename_lower.endswith(".csv")):
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={
                    "error": "Invalid file. Only PDF files (.pdf) and CSV files (.csv) are supported.",
                    "code": "INVALID_FILE",
                },
            )

        # 1A. CSV Upload Batch Processing Flow
        if filename_lower.endswith(".csv"):
            try:
                file_bytes = await file.read()
                csv_batch = analyze_csv_document(file_bytes, file.filename)
            except InvalidFileError as e:
                return JSONResponse(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    content={"error": str(e), "code": "INVALID_FILE"},
                )
            except AnalysisError as e:
                return JSONResponse(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    content={"error": str(e), "code": "ANALYSIS_FAILED"},
                )
            except Exception as e:
                return JSONResponse(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    content={"error": f"Failed to process CSV document: {str(e)}", "code": "ANALYSIS_FAILED"},
                )

            persisted_ids = []
            errors = list(csv_batch.get("errors", []))

            for item in csv_batch.get("products", []):
                raw_prod = item["product"]
                row_idx = item["row_index"]
                try:
                    canonical_prod = validate_member1_output(raw_prod)
                    saved = upsert_product(canonical_prod, db)
                    persisted_ids.append(saved.product_id)
                except Exception as e:
                    errors.append({
                        "row_index": row_idx,
                        "part_num": raw_prod.get("product_id", ""),
                        "error": f"Database validation/storage error: {str(e)}",
                    })

            return JSONResponse(
                status_code=status.HTTP_200_OK,
                content={
                    "status": "completed",
                    "message": f"CSV batch processing complete: {len(persisted_ids)} products created/updated, {len(errors)} failed.",
                    "processed": len(persisted_ids),
                    "failed": len(errors),
                    "product_ids": persisted_ids,
                    "product_id": persisted_ids[0] if persisted_ids else None,
                    "is_batch": True,
                    "errors": errors,
                },
            )

        # 1B. PDF Upload Single Document Processing Flow
        try:
            file_bytes = await file.read()
            raw_data = analyze_pdf_document(file_bytes, file.filename)
        except InvalidFileError as e:
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={
                    "error": str(e),
                    "code": "INVALID_FILE",
                },
            )
        except NoTextExtractedError as e:
            return JSONResponse(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                content={
                    "error": str(e),
                    "code": "NO_TEXT_EXTRACTED",
                },
            )
        except AnalysisError as e:
            return JSONResponse(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                content={
                    "error": str(e),
                    "code": "ANALYSIS_FAILED",
                },
            )
        except Exception:
            return JSONResponse(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                content={
                    "error": "Failed to process PDF document",
                    "code": "ANALYSIS_FAILED",
                },
            )

    # 2. Handle direct JSON payload (from Member 1 AI pipeline / API client / automated tests)
    elif "application/json" in content_type:
        try:
            raw_data = await request.json()
        except Exception:
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={
                    "error": "Invalid JSON body",
                    "code": "INVALID_REQUEST",
                },
            )
    else:
        # Fallback if content-type is missing or unexpected
        try:
            raw_data = await request.json()
        except Exception:
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={
                    "error": "Invalid request. Please upload a PDF file via multipart/form-data or send application/json.",
                    "code": "INVALID_FILE",
                },
            )

    # 3. Validate extracted/received payload against Canonical Pydantic Schema
    try:
        validated_product = validate_member1_output(raw_data)
    except Member1ValidationError:
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content={
                "error": "Validation failed",
                "code": "VALIDATION_ERROR",
            },
        )
    except Exception:
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content={
                "error": "Validation failed",
                "code": "VALIDATION_ERROR",
            },
        )

    # 4. Persist payload via Product Service
    try:
        saved_product = upsert_product(validated_product, db)
        return AnalyzeResponse(
            product_id=saved_product.product_id,
            status="completed",
            message="Product analyzed and stored successfully",
        )
    except Exception:
        db.rollback()
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "error": "Database error while storing product",
                "code": "DATABASE_ERROR",
            },
        )
