from typing import Optional
from fastapi import APIRouter, Depends, File, Request, UploadFile, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from database.database import get_db
from schemas.product import AnalyzeResponse
from schemas.common import ErrorResponse
from services.ai_engine import analyze_pdf_document, InvalidFileError, AnalysisError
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
    summary="Analyze PDF product document or ingest structured product data",
)
async def analyze_product(
    request: Request,
    file: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db),
):
    """
    Accept an uploaded PDF datasheet (multipart/form-data) from the frontend
    or structured JSON data from the AI pipeline, extract and validate it against the canonical contract,
    and persist/upsert into the SQLite database.
    """
    content_type = request.headers.get("content-type", "")

    # 1. Handle PDF Upload via multipart/form-data
    if "multipart/form-data" in content_type or file is not None:
        if file is None or not file.filename:
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={
                    "error": "No file uploaded. Please upload a valid PDF document.",
                    "code": "INVALID_FILE",
                },
            )

        if not file.filename.lower().endswith(".pdf"):
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={
                    "error": "Invalid file. Only PDF files (.pdf) are supported.",
                    "code": "INVALID_FILE",
                },
            )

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
