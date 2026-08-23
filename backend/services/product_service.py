from sqlalchemy.orm import Session
from models.product import Product as ProductModel
from models.attribute import Attribute as AttributeModel
from models.evidence import Evidence as EvidenceModel
from models.conflict import Conflict as ConflictModel
from schemas.product import Product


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
                evidence_id=f"evi_{attr.id}",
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
