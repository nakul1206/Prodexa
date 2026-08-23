from typing import Optional, Tuple
from sqlalchemy.orm import Session
from models.product import Product as ProductModel
from models.attribute import Attribute as AttributeModel
from models.evidence import Evidence as EvidenceModel
from models.conflict import Conflict as ConflictModel
from schemas.product import Product
from schemas.attribute import AttributeUpdateRequest
from schemas.conflict import ConflictResolveRequest


def recompute_review_required(product: ProductModel) -> bool:
    """
    Recompute review_required flag for a product.
    Returns True if:
    - Any conflict has status 'review' or 'unresolved', OR
    - Any attribute has status 'review' or 'conflict'.
    Returns False otherwise.
    """
    has_unresolved_conflict = any(
        c.resolution_status in ("review", "unresolved") for c in product.conflicts
    )
    has_review_attr = any(
        a.status in ("review", "conflict") for a in product.attributes
    )
    return bool(has_unresolved_conflict or has_review_attr)


def upsert_product(validated_product: Product, db: Session) -> ProductModel:
    """
    Persist or update a validated ProductIQ product and its associated
    attributes, evidence citations, and conflicts in the SQLite database.

    Ensures transactional safety and prevents duplicate records by cleanly
    replacing existing product entries on collision.
    """
    # 1. Check if product already exists
    existing_product = (
        db.query(ProductModel)
        .filter(ProductModel.product_id == validated_product.product_id)
        .first()
    )

    if existing_product:
        # Delete existing product so child records cascade cleanly and are replaced
        db.delete(existing_product)
        db.flush()

    # 2. Construct Product Model
    db_product = ProductModel(
        product_id=validated_product.product_id,
        product_name=validated_product.product_name,
        category=validated_product.category,
        manufacturer=validated_product.manufacturer,
        brand=validated_product.brand,
        completeness_score=validated_product.completeness_score,
        overall_confidence=validated_product.overall_confidence,
        review_required=validated_product.review_required,
    )

    # 3. Construct Attributes & Evidence
    for attr in validated_product.attributes:
        attr_model = AttributeModel(
            attribute_id=attr.id,
            product_id=db_product.product_id,
            name=attr.name,
            value=attr.value or "",
            unit=attr.unit,
            normalized_value=attr.normalized_value,
            normalized_unit=attr.normalized_unit,
            confidence=attr.confidence,
            status=attr.status.value if hasattr(attr.status, "value") else str(attr.status),
        )

        # Link source & evidence if present
        if attr.source or attr.evidence:
            evi_model = EvidenceModel(
                evidence_id=f"evi_{db_product.product_id}_{attr.id}",
                attribute_id=attr.id,
                source_file=attr.source.file if attr.source else "",
                page=attr.source.page if attr.source else None,
                evidence_text=attr.evidence,
            )
            attr_model.evidence.append(evi_model)

        db_product.attributes.append(attr_model)

    # 4. Construct Conflicts
    for conf in validated_product.conflicts:
        val1 = conf.conflicting_values[0] if len(conf.conflicting_values) > 0 else None
        val2 = conf.conflicting_values[1] if len(conf.conflicting_values) > 1 else None

        conf_model = ConflictModel(
            conflict_id=conf.id,
            product_id=db_product.product_id,
            attribute_name=conf.attribute_name,
            source_1_file=val1.source.file if val1 and val1.source else "",
            source_1_page=val1.source.page if val1 and val1.source else None,
            value_1=val1.value if val1 else "",
            source_2_file=val2.source.file if val2 and val2.source else "",
            source_2_page=val2.source.page if val2 and val2.source else None,
            value_2=val2.value if val2 else "",
            resolution_status=conf.status or "unresolved",
        )
        db_product.conflicts.append(conf_model)

    # 5. Commit & Refresh
    db.add(db_product)
    db.commit()
    db.refresh(db_product)

    return db_product


def update_attribute_service(
    product_id: str,
    attribute_id: str,
    updates: AttributeUpdateRequest,
    db: Session,
) -> Tuple[Optional[ProductModel], Optional[str]]:
    """
    Update an existing attribute in SQLite and recompute product-level review_required status.
    Returns (updated_product, error_code).
    """
    db_product = (
        db.query(ProductModel).filter(ProductModel.product_id == product_id).first()
    )
    if not db_product:
        return None, "PRODUCT_NOT_FOUND"

    db_attr = next(
        (a for a in db_product.attributes if a.attribute_id == attribute_id),
        None,
    )
    if not db_attr:
        return None, "ATTRIBUTE_NOT_FOUND"

    if updates.value is not None:
        db_attr.value = updates.value
    if updates.unit is not None:
        db_attr.unit = updates.unit
    if updates.normalized_value is not None:
        db_attr.normalized_value = updates.normalized_value
    if updates.normalized_unit is not None:
        db_attr.normalized_unit = updates.normalized_unit
    if updates.confidence is not None:
        db_attr.confidence = updates.confidence
    if updates.status is not None:
        db_attr.status = (
            updates.status.value
            if hasattr(updates.status, "value")
            else str(updates.status)
        )

    # Recompute review_required
    db_product.review_required = recompute_review_required(db_product)

    db.commit()
    db.refresh(db_product)
    return db_product, None


def resolve_conflict_service(
    product_id: str,
    conflict_id: str,
    resolution: ConflictResolveRequest,
    db: Session,
) -> Tuple[Optional[ProductModel], Optional[str]]:
    """
    Resolve a data conflict in SQLite, synchronize attribute if requested, and recompute review_required.
    Returns (updated_product, error_code).
    """
    db_product = (
        db.query(ProductModel).filter(ProductModel.product_id == product_id).first()
    )
    if not db_product:
        return None, "PRODUCT_NOT_FOUND"

    db_conf = next(
        (c for c in db_product.conflicts if c.conflict_id == conflict_id),
        None,
    )
    if not db_conf:
        return None, "CONFLICT_NOT_FOUND"

    db_conf.resolution_status = resolution.status or "resolved"

    # Synchronize attribute if chosen value is provided
    chosen_value = resolution.resolved_value or resolution.value
    if chosen_value:
        matching_attr = next(
            (a for a in db_product.attributes if a.name == db_conf.attribute_name),
            None,
        )
        if matching_attr and matching_attr.status == "conflict":
            matching_attr.status = "verified"

    # Recompute review_required
    db_product.review_required = recompute_review_required(db_product)

    db.commit()
    db.refresh(db_product)
    return db_product, None
