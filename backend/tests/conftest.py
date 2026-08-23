import sys
from pathlib import Path

# Add backend directory to sys.path
backend_dir = Path(__file__).resolve().parent.parent
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from database.database import Base, get_db
from main import app
from models.product import Product as ProductModel
from models.attribute import Attribute as AttributeModel
from models.evidence import Evidence as EvidenceModel
from models.conflict import Conflict as ConflictModel

# Isolated in-memory SQLite database for tests
TEST_DATABASE_URL = "sqlite:///:memory:"

test_engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)


def seed_test_db(db):
    """Seed isolated in-memory test database with canonical HV-200 data."""
    product = ProductModel(
        product_id="HV-200",
        product_name="Hydraulic Valve HV-200",
        category="Industrial Valve",
        manufacturer="Example Industries",
        brand="Example Brand",
        completeness_score=100,
        overall_confidence=89,
        review_required=True,
    )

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

    for attr_info in attributes_data:
        attr_model = AttributeModel(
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
        for evi_info in attr_info["evidence"]:
            evi_model = EvidenceModel(
                evidence_id=evi_info["evidence_id"],
                attribute_id=attr_model.attribute_id,
                source_file=evi_info["source_file"],
                page=evi_info["page"],
                evidence_text=evi_info["evidence_text"],
            )
            attr_model.evidence.append(evi_model)
        product.attributes.append(attr_model)

    conflict = ConflictModel(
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

    db.add(product)
    db.commit()


@pytest.fixture(scope="function")
def db_session():
    """Create a fresh isolated in-memory database session for each test."""
    Base.metadata.create_all(bind=test_engine)
    session = TestingSessionLocal()
    seed_test_db(session)
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=test_engine)


@pytest.fixture(scope="function")
def client(db_session):
    """FastAPI TestClient configured with isolated test database."""
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
