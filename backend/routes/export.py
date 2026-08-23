from fastapi import APIRouter, Depends, Response, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from database.database import get_db
from models.product import Product as ProductModel
from schemas.common import ErrorResponse
from schemas.product import Product
from routes.products import build_canonical_product

router = APIRouter(prefix="/api/products", tags=["export"])


@router.get(
    "/{product_id}/export",
    response_model=Product,
    responses={
        200: {
            "description": "Downloadable canonical ProductIQ JSON file",
            "content": {"application/json": {}},
        },
        404: {
            "model": ErrorResponse,
            "description": "Product not found",
        },
    },
    summary="Export product as downloadable JSON",
)
def export_product_json(product_id: str, db: Session = Depends(get_db)):
    """
    Retrieve the complete canonical ProductIQ data for the requested product from the
    SQLite database and return it as a downloadable JSON attachment file.
    """
    db_product = (
        db.query(ProductModel).filter(ProductModel.product_id == product_id).first()
    )
    if not db_product:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={"error": "Product not found", "code": "PRODUCT_NOT_FOUND"},
        )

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
