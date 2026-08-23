import sys
from pathlib import Path

# Ensure backend root is on sys.path
backend_dir = Path(__file__).resolve().parent.parent
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))

from database.database import SessionLocal
from database.init_db import init_db
from models.product import Product
from models.attribute import Attribute
from models.evidence import Evidence
from models.conflict import Conflict


def seed_mock_data(reset: bool = True):
    """
    Seed productiq.db with canonical mock product HV-200.
    
    Idempotency:
    If HV-200 already exists and reset is True, it removes the existing product record
    (which cascades to its attributes, evidence, and conflicts) before re-inserting.
    This guarantees that running the script multiple times never creates duplicates.
    """
    # Ensure all tables exist
    init_db()

    db = SessionLocal()
    try:
        # Check if product HV-200 already exists
        existing_product = db.query(Product).filter(Product.product_id == "HV-200").first()
        if existing_product:
            if reset:
                print("Found existing mock product 'HV-200'. Resetting record for a clean seed...")
                db.delete(existing_product)
                db.commit()
            else:
                print("Mock product 'HV-200' already exists. Skipping insertion.")
                return existing_product

        # 1. Prepare Attributes and Evidence
        attributes_data = [
            {
                "id": "attr_001",
                "name": "Maximum Pressure",
                "value": "200",
                "unit": "bar",
                "normalized_value": "200",
                "normalized_unit": "bar",
                "confidence": 98,
                "status": "verified",
                "evidence": [
                    {
                        "evidence_id": "evi_001",
                        "source_file": "datasheet.pdf",
                        "page": 4,
                        "evidence_text": "Maximum operating pressure: 200 bar",
                    }
                ],
            },
            {
                "id": "attr_002",
                "name": "Material",
                "value": "SS316",
                "unit": None,
                "normalized_value": "SS316",
                "normalized_unit": None,
                "confidence": 94,
                "status": "verified",
                "evidence": [
                    {
                        "evidence_id": "evi_002",
                        "source_file": "datasheet.pdf",
                        "page": 2,
                        "evidence_text": "Body material: Stainless Steel 316 (SS316)",
                    }
                ],
            },
            {
                "id": "attr_003",
                "name": "Operating Temperature",
                "value": "-20 to 120",
                "unit": "°C",
                "normalized_value": "-20 to 120",
                "normalized_unit": "°C",
                "confidence": 91,
                "status": "verified",
                "evidence": [
                    {
                        "evidence_id": "evi_003",
                        "source_file": "datasheet.pdf",
                        "page": 4,
                        "evidence_text": "Operating temperature range: -20°C to 120°C",
                    }
                ],
            },
            {
                "id": "attr_004",
                "name": "Weight",
                "value": "4.8",
                "unit": "kg",
                "normalized_value": "4.8",
                "normalized_unit": "kg",
                "confidence": 63,
                "status": "inferred",
                "evidence": [
                    {
                        "evidence_id": "evi_004",
                        "source_file": "catalog.pdf",
                        "page": 7,
                        "evidence_text": "Approximate unit shipping weight: 4.8 kg",
                    }
                ],
            },
            {
                "id": "attr_005",
                "name": "Certification",
                "value": "ISO 9001",
                "unit": None,
                "normalized_value": "ISO 9001",
                "normalized_unit": None,
                "confidence": 97,
                "status": "verified",
                "evidence": [
                    {
                        "evidence_id": "evi_005",
                        "source_file": "spec_sheet.pdf",
                        "page": 1,
                        "evidence_text": "Manufactured under ISO 9001 certified quality management",
                    }
                ],
            },
        ]

        # Calculate metrics:
        # - Completeness score: 5 attributes populated out of 5 required = 100%
        # - Overall confidence: average of attribute confidences (98 + 94 + 91 + 63 + 97) / 5 = 88.6 -> 89
        # - Review required: True because a conflict exists with status 'review'
        confidence_values = [attr["confidence"] for attr in attributes_data]
        completeness_score = int((len(attributes_data) / 5) * 100)
        overall_confidence = int(round(sum(confidence_values) / len(confidence_values)))
        review_required = True

        # 2. Create Product instance
        product = Product(
            product_id="HV-200",
            product_name="Hydraulic Valve HV-200",
            category="Industrial Valve",
            manufacturer="Example Industries",
            brand="Example Brand",
            completeness_score=completeness_score,
            overall_confidence=overall_confidence,
            review_required=review_required,
        )

        # 3. Add Attributes & Evidence
        for attr_info in attributes_data:
            attr_model = Attribute(
                attribute_id=attr_info["id"],
                product_id=product.product_id,
                name=attr_info["name"],
                value=attr_info["value"],
                unit=attr_info["unit"],
                normalized_value=attr_info["normalized_value"],
                normalized_unit=attr_info["normalized_unit"],
                confidence=attr_info["confidence"],
                status=attr_info["status"],
            )
            for evi_info in attr_info.get("evidence", []):
                evi_model = Evidence(
                    evidence_id=evi_info["evidence_id"],
                    attribute_id=attr_model.attribute_id,
                    source_file=evi_info["source_file"],
                    page=evi_info["page"],
                    evidence_text=evi_info["evidence_text"],
                )
                attr_model.evidence.append(evi_model)
            product.attributes.append(attr_model)

        # 4. Add Conflict
        conflict = Conflict(
            conflict_id="conf_001",
            product_id=product.product_id,
            attribute_name="Maximum Pressure",
            source_1_file="website",
            source_1_page=None,
            value_1="200 bar",
            source_2_file="catalog.pdf",
            source_2_page=7,
            value_2="250 bar",
            resolution_status="review",
        )
        product.conflicts.append(conflict)

        # Save to database
        db.add(product)
        db.commit()
        db.refresh(product)

        print("Mock data seeded successfully!")
        print(f"Product ID: {product.product_id} ({product.product_name})")
        print(f"Category: {product.category} | Manufacturer: {product.manufacturer}")
        print(f"Completeness Score: {product.completeness_score}% | Overall Confidence: {product.overall_confidence}% | Review Required: {product.review_required}")
        print(f"Attributes count: {len(product.attributes)}")
        for a in product.attributes:
            evi_count = len(a.evidence)
            print(f"  - [{a.attribute_id}] {a.name}: {a.value} {a.unit or ''} | Confidence: {a.confidence}% | Status: {a.status} | Evidence count: {evi_count}")
        print(f"Conflicts count: {len(product.conflicts)}")
        for c in product.conflicts:
            print(f"  - [{c.conflict_id}] {c.attribute_name}: '{c.value_1}' ({c.source_1_file}) vs '{c.value_2}' ({c.source_2_file}, p.{c.source_2_page}) [Status: {c.resolution_status}]")

        return product
    finally:
        db.close()


if __name__ == "__main__":
    seed_mock_data()
