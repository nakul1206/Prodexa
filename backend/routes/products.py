from typing import List
from fastapi import APIRouter, Depends, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from database.database import get_db
from models.product import Product as ProductModel
from schemas.product import Product, ProductListItem, ProductListResponse
from schemas.attribute import (
    Attribute,
    AttributeUpdateRequest,
    AttributesListResponse,
    EvidenceItem,
    EvidenceListResponse,
)
from schemas.conflict import (
    Conflict,
    ConflictResolveRequest,
    ConflictValue,
    ConflictsListResponse,
)
from schemas.common import Source, ErrorResponse
from schemas.enums import AttributeStatus
from services.product_service import (
    update_attribute_service,
    resolve_conflict_service,
)

router = APIRouter(prefix="/api/products", tags=["products"])


def _transform_attributes(db_attributes) -> List[Attribute]:
    """Transform SQLAlchemy Attribute models into Pydantic Attribute schemas."""
    attributes = []
    for attr in db_attributes:
        source_obj = Source(file="", page=None)
        evidence_text = None
        if attr.evidence:
            primary_evidence = attr.evidence[0]
            source_obj = Source(
                file=primary_evidence.source_file,
                page=primary_evidence.page,
            )
            evidence_text = primary_evidence.evidence_text

        attributes.append(
            Attribute(
                id=attr.attribute_id,
                name=attr.name,
                value=attr.value,
                unit=attr.unit,
                normalized_value=attr.normalized_value,
                normalized_unit=attr.normalized_unit,
                confidence=attr.confidence,
                status=AttributeStatus(attr.status),
                source=source_obj,
                evidence=evidence_text,
            )
        )
    return attributes


def _transform_conflicts(db_conflicts) -> List[Conflict]:
    """Transform SQLAlchemy Conflict models into Pydantic Conflict schemas."""
    conflicts = []
    for conf in db_conflicts:
        conflicting_values = [
            ConflictValue(
                value=conf.value_1,
                source=Source(file=conf.source_1_file, page=conf.source_1_page),
            ),
            ConflictValue(
                value=conf.value_2,
                source=Source(file=conf.source_2_file, page=conf.source_2_page),
            ),
        ]
        conflicts.append(
            Conflict(
                id=conf.conflict_id,
                attribute_name=conf.attribute_name,
                status=conf.resolution_status,
                conflicting_values=conflicting_values,
            )
        )
    return conflicts


def _transform_evidence(db_attributes) -> List[EvidenceItem]:
    """Extract and transform all evidence items across attributes for a product."""
    evidence_items = []
    for attr in db_attributes:
        for ev in attr.evidence:
            evidence_items.append(
                EvidenceItem(
                    attribute_id=attr.attribute_id,
                    attribute_name=attr.name,
                    evidence=ev.evidence_text or "",
                    source=Source(file=ev.source_file, page=ev.page),
                    confidence=attr.confidence,
                )
            )
    return evidence_items


@router.get(
    "",
    response_model=ProductListResponse,
    summary="List all products",
)
def list_products(db: Session = Depends(get_db)):
    """Fetch all products from the database with lightweight summary metadata."""
    products = db.query(ProductModel).all()
    items = [
        ProductListItem(
            product_id=p.product_id,
            product_name=p.product_name,
            category=p.category,
            manufacturer=p.manufacturer,
            brand=p.brand,
            completeness_score=p.completeness_score,
            overall_confidence=p.overall_confidence,
            review_required=p.review_required,
            total_attributes=len(p.attributes),
            total_conflicts=len(p.conflicts),
        )
        for p in products
    ]
    return ProductListResponse(total=len(items), products=items)


def build_canonical_product(db_product: ProductModel) -> Product:
    """Helper to convert a ProductModel database entity to canonical Product schema."""
    attributes = _transform_attributes(db_product.attributes)
    conflicts = _transform_conflicts(db_product.conflicts)
    return Product(
        product_id=db_product.product_id,
        product_name=db_product.product_name,
        category=db_product.category,
        manufacturer=db_product.manufacturer,
        brand=db_product.brand,
        completeness_score=db_product.completeness_score,
        overall_confidence=db_product.overall_confidence,
        attributes=attributes,
        conflicts=conflicts,
        review_required=db_product.review_required,
    )


@router.get(
    "/{product_id}",
    response_model=Product,
    responses={
        404: {
            "model": ErrorResponse,
            "description": "Product not found",
        }
    },
    summary="Get full canonical product",
)
def get_product(product_id: str, db: Session = Depends(get_db)):
    """Fetch a complete canonical product representation by ID."""
    db_product = db.query(ProductModel).filter(ProductModel.product_id == product_id).first()
    if not db_product:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={"error": "Product not found", "code": "PRODUCT_NOT_FOUND"},
        )

    return build_canonical_product(db_product)


@router.get(
    "/{product_id}/attributes",
    response_model=AttributesListResponse,
    responses={
        404: {
            "model": ErrorResponse,
            "description": "Product not found",
        }
    },
    summary="Get product attributes",
)
def get_product_attributes(product_id: str, db: Session = Depends(get_db)):
    """Fetch all attributes belonging to the specified product."""
    db_product = db.query(ProductModel).filter(ProductModel.product_id == product_id).first()
    if not db_product:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={"error": "Product not found", "code": "PRODUCT_NOT_FOUND"},
        )

    attributes = _transform_attributes(db_product.attributes)
    return AttributesListResponse(
        product_id=db_product.product_id,
        total=len(attributes),
        attributes=attributes,
    )


@router.get(
    "/{product_id}/evidence",
    response_model=EvidenceListResponse,
    responses={
        404: {
            "model": ErrorResponse,
            "description": "Product not found",
        }
    },
    summary="Get product evidence citations",
)
def get_product_evidence(product_id: str, db: Session = Depends(get_db)):
    """Fetch all evidence citations for the specified product."""
    db_product = db.query(ProductModel).filter(ProductModel.product_id == product_id).first()
    if not db_product:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={"error": "Product not found", "code": "PRODUCT_NOT_FOUND"},
        )

    evidence_items = _transform_evidence(db_product.attributes)
    return EvidenceListResponse(
        product_id=db_product.product_id,
        total=len(evidence_items),
        evidence=evidence_items,
    )


@router.get(
    "/{product_id}/conflicts",
    response_model=ConflictsListResponse,
    responses={
        404: {
            "model": ErrorResponse,
            "description": "Product not found",
        }
    },
    summary="Get product conflicts",
)
def get_product_conflicts(product_id: str, db: Session = Depends(get_db)):
    """Fetch all data conflicts for the specified product."""
    db_product = db.query(ProductModel).filter(ProductModel.product_id == product_id).first()
    if not db_product:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={"error": "Product not found", "code": "PRODUCT_NOT_FOUND"},
        )

    conflicts = _transform_conflicts(db_product.conflicts)
    return ConflictsListResponse(
        product_id=db_product.product_id,
        total=len(conflicts),
        conflicts=conflicts,
    )


@router.patch(
    "/{product_id}/attributes/{attr_id}",
    response_model=Product,
    responses={
        404: {
            "model": ErrorResponse,
            "description": "Product or attribute not found",
        },
        422: {
            "model": ErrorResponse,
            "description": "Validation error",
        },
    },
    summary="Update product attribute",
)
def update_product_attribute(
    product_id: str,
    attr_id: str,
    updates: AttributeUpdateRequest,
    db: Session = Depends(get_db),
):
    """
    Update specific fields of an attribute (e.g. status, normalized_value, unit, confidence)
    and recompute the overall product review_required status in SQLite.
    """
    updated_product, error_code = update_attribute_service(
        product_id=product_id,
        attribute_id=attr_id,
        updates=updates,
        db=db,
    )

    if error_code == "PRODUCT_NOT_FOUND":
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={"error": "Product not found", "code": "PRODUCT_NOT_FOUND"},
        )
    elif error_code == "ATTRIBUTE_NOT_FOUND":
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={
                "error": f"Attribute '{attr_id}' not found for product '{product_id}'",
                "code": "ATTRIBUTE_NOT_FOUND",
            },
        )

    return build_canonical_product(updated_product)


@router.post(
    "/{product_id}/conflicts/{conflict_id}/resolve",
    response_model=Product,
    responses={
        404: {
            "model": ErrorResponse,
            "description": "Product or conflict not found",
        },
        422: {
            "model": ErrorResponse,
            "description": "Validation error",
        },
    },
    summary="Resolve product conflict",
)
def resolve_product_conflict(
    product_id: str,
    conflict_id: str,
    resolution: ConflictResolveRequest,
    db: Session = Depends(get_db),
):
    """
    Resolve a specific data conflict for a product, optionally accept a chosen value,
    and update product review_required state accordingly.
    """
    updated_product, error_code = resolve_conflict_service(
        product_id=product_id,
        conflict_id=conflict_id,
        resolution=resolution,
        db=db,
    )

    if error_code == "PRODUCT_NOT_FOUND":
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={"error": "Product not found", "code": "PRODUCT_NOT_FOUND"},
        )
    elif error_code == "CONFLICT_NOT_FOUND":
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={
                "error": f"Conflict '{conflict_id}' not found for product '{product_id}'",
                "code": "CONFLICT_NOT_FOUND",
            },
        )

    return build_canonical_product(updated_product)
