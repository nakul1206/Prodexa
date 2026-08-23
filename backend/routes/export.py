import csv
import io
import sys
from pathlib import Path
from typing import Optional
from fastapi import APIRouter, Depends, Query, Response, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from database.database import get_db
from models.product import Product as ProductModel
from schemas.common import ErrorResponse
from schemas.product import Product
from routes.products import build_canonical_product

# Ensure ai-engine is accessible for delivery mapping schemas and helpers
AI_ENGINE_DIR = Path(__file__).resolve().parent.parent.parent / "ai-engine"
if str(AI_ENGINE_DIR) not in sys.path:
    sys.path.insert(0, str(AI_ENGINE_DIR))

from app.delivery_mapper import get_expected_columns, map_to_delivery_format
from app.schemas import (
    ProductIntelligence,
    Attribute as AiAttribute,
    SourceEvidence,
)

EXPECTED_FORMAT_CSV = AI_ENGINE_DIR / "data" / "input" / "Unihack_ Expected Output - Delivery Format.csv"

router = APIRouter(prefix="/api/products", tags=["export"])


def _canonical_to_product_intelligence(canonical_product: Product) -> ProductIntelligence:
    """Adapt canonical Product Pydantic schema to AI Engine ProductIntelligence schema."""
    ai_attributes = []
    for a in canonical_product.attributes:
        ai_attributes.append(
            AiAttribute(
                id=a.id,
                name=a.name,
                value=a.value or "",
                unit=a.unit,
                normalized_value=a.normalized_value,
                normalized_unit=a.normalized_unit,
                confidence=a.confidence,
                status=a.status.value if hasattr(a.status, "value") else str(a.status),
                source=SourceEvidence(
                    file=a.source.file if a.source else "",
                    page=a.source.page if a.source else None,
                ),
                evidence=a.evidence or "",
            )
        )

    return ProductIntelligence(
        product_id=canonical_product.product_id,
        product_name=canonical_product.product_name,
        category=canonical_product.category,
        manufacturer=canonical_product.manufacturer or "Unknown",
        brand=canonical_product.brand,
        completeness_score=canonical_product.completeness_score,
        overall_confidence=canonical_product.overall_confidence,
        attributes=ai_attributes,
        conflicts=[],
        review_required=canonical_product.review_required,
        delivery_fields={},
    )


def _export_csv_response(db_product: ProductModel) -> Response:
    canonical_product = build_canonical_product(db_product)
    product_intelligence = _canonical_to_product_intelligence(canonical_product)

    if EXPECTED_FORMAT_CSV.exists():
        expected_cols = get_expected_columns(str(EXPECTED_FORMAT_CSV))
    else:
        expected_cols = [
            "Mfg_Part_Num", "Part_Desc", "MANUFACTURER_NAME", "BRAND_NAME",
            "Product Name", "SHORT_DESC", "LONG_DESC1"
        ]

    delivery_row = map_to_delivery_format(product_intelligence, expected_cols)

    stream = io.StringIO()
    writer = csv.DictWriter(stream, fieldnames=expected_cols)
    writer.writeheader()
    writer.writerow(delivery_row)
    csv_content = stream.getvalue()

    filename = f"{db_product.product_id}_export.csv"
    headers = {
        "Content-Disposition": f'attachment; filename="{filename}"',
    }

    return Response(
        content=csv_content,
        media_type="text/csv",
        headers=headers,
    )


@router.get(
    "/{product_id}/export.csv",
    responses={
        200: {
            "description": "Downloadable canonical ProductIQ CSV delivery file",
            "content": {"text/csv": {}},
        },
        404: {
            "model": ErrorResponse,
            "description": "Product not found",
        },
    },
    summary="Export product as downloadable CSV delivery format",
)
def export_product_csv_route(product_id: str, db: Session = Depends(get_db)):
    """
    Retrieve the product and export as a single-row CSV formatted according to the
    delivery format schema with MANUFACTURER_NAME and BRAND_NAME.
    """
    db_product = (
        db.query(ProductModel).filter(ProductModel.product_id == product_id).first()
    )
    if not db_product:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={"error": "Product not found", "code": "PRODUCT_NOT_FOUND"},
        )
    return _export_csv_response(db_product)


@router.get(
    "/{product_id}/export",
    response_model=Product,
    responses={
        200: {
            "description": "Downloadable canonical ProductIQ JSON or CSV file",
            "content": {"application/json": {}, "text/csv": {}},
        },
        404: {
            "model": ErrorResponse,
            "description": "Product not found",
        },
    },
    summary="Export product as downloadable JSON or CSV",
)
def export_product(
    product_id: str,
    format: Optional[str] = Query("json", description="Export format: 'json' or 'csv'"),
    db: Session = Depends(get_db),
):
    """
    Retrieve the complete canonical ProductIQ data for the requested product from the
    SQLite database and return it as a downloadable JSON or CSV attachment file.
    """
    db_product = (
        db.query(ProductModel).filter(ProductModel.product_id == product_id).first()
    )
    if not db_product:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={"error": "Product not found", "code": "PRODUCT_NOT_FOUND"},
        )

    if format and format.lower() == "csv":
        return _export_csv_response(db_product)

    canonical_product = build_canonical_product(db_product)
    json_content = canonical_product.model_dump_json(indent=2)
    filename = f"{product_id}_export.json"

    headers = {
        "Content-Disposition": f'attachment; filename="{filename}"',
    }

    return Response(
        content=json_content,
        media_type="application/json",
        headers=headers,
    )
