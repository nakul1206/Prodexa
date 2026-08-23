import json
from pathlib import Path
import pytest
from services.member1_adapter import validate_member1_output, Member1ValidationError
from schemas.product import Product


AI_SAMPLE_JSON_PATH = Path(__file__).resolve().parent.parent.parent / "ai-engine" / "data" / "output" / "sample_product_intelligence.json"


def test_adapter_transforms_real_sample_product_intelligence():
    """Test that real output produced by AI Engine (with delivery_fields) validates cleanly."""
    assert AI_SAMPLE_JSON_PATH.exists(), f"Sample file not found at {AI_SAMPLE_JSON_PATH}"
    with open(AI_SAMPLE_JSON_PATH, "r", encoding="utf-8") as f:
        ai_data = json.load(f)

    # Validate that delivery_fields is present in AI Engine output
    assert "delivery_fields" in ai_data

    # Transform and validate through adapter
    product = validate_member1_output(ai_data)
    assert isinstance(product, Product)
    assert product.product_id == ai_data["product_id"]
    assert product.product_name == ai_data["product_name"]
    assert product.manufacturer == ai_data["manufacturer"]
    assert product.brand == ai_data.get("brand")
    assert product.completeness_score == ai_data["completeness_score"]
    assert product.overall_confidence == ai_data["overall_confidence"]
    assert len(product.attributes) == len(ai_data["attributes"])

    # Ensure source object is cleaned to only file and page
    for attr in product.attributes:
        assert hasattr(attr.source, "file")
        assert hasattr(attr.source, "page")
        assert not hasattr(attr.source, "field")


def test_adapter_transforms_ai_engine_conflicts():
    """Test AI Engine conflict format with source_1, value_1, source_2, value_2."""
    ai_payload_with_conflict = {
        "product_id": "TEST-AI-CONF-01",
        "product_name": "Industrial Pressure Gauge",
        "category": "Gauges",
        "manufacturer": "MetricFlow",
        "completeness_score": 90,
        "overall_confidence": 85,
        "review_required": True,
        "attributes": [
            {
                "id": "attr_001",
                "name": "Max Pressure",
                "value": "100",
                "unit": "bar",
                "normalized_value": "100",
                "normalized_unit": "bar",
                "confidence": 95,
                "status": "conflict",
                "source": {
                    "file": "datasheet.pdf",
                    "page": 1,
                    "field": "SpecTable"
                },
                "evidence": "100 bar rated"
            }
        ],
        "conflicts": [
            {
                "attribute_name": "Max Pressure",
                "source_1": {
                    "file": "datasheet.pdf",
                    "page": 1,
                    "field": "SpecTable"
                },
                "value_1": "100 bar",
                "source_2": {
                    "file": "catalog.pdf",
                    "page": 4,
                    "field": "Overview"
                },
                "value_2": "160 bar",
                "resolution_status": "review"
            }
        ],
        "delivery_fields": {
            "SHORT_DESC": {
                "field": "SHORT_DESC",
                "value": "Sample description",
                "status": "inferred",
                "confidence": 85,
                "evidence": "Sample evidence",
                "source": {"file": "datasheet.pdf", "page": 1, "field": "Desc"}
            }
        }
    }

    product = validate_member1_output(ai_payload_with_conflict)
    assert isinstance(product, Product)
    assert len(product.conflicts) == 1

    conf = product.conflicts[0]
    assert conf.attribute_name == "Max Pressure"
    assert conf.status == "review"
    assert len(conf.conflicting_values) == 2
    assert conf.conflicting_values[0].value == "100 bar"
    assert conf.conflicting_values[0].source.file == "datasheet.pdf"
    assert conf.conflicting_values[0].source.page == 1
    assert conf.conflicting_values[1].value == "160 bar"
    assert conf.conflicting_values[1].source.file == "catalog.pdf"
    assert conf.conflicting_values[1].source.page == 4


def test_api_analyze_ingests_ai_engine_output(client):
    """Test full API round-trip: POST /api/analyze with AI Engine output and verify database persistence."""
    assert AI_SAMPLE_JSON_PATH.exists()
    with open(AI_SAMPLE_JSON_PATH, "r", encoding="utf-8") as f:
        ai_data = json.load(f)

    # Post real AI output to FastAPI backend endpoint
    response = client.post("/api/analyze", json=ai_data)
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "completed"
    assert data["product_id"] == "DCB518ASTS06G"

    # Query GET /api/products/DCB518ASTS06G
    get_res = client.get("/api/products/DCB518ASTS06G")
    assert get_res.status_code == 200
    persisted = get_res.json()
    assert persisted["product_id"] == "DCB518ASTS06G"
    assert persisted["manufacturer"] == "Freud Inc"
    assert len(persisted["attributes"]) == len(ai_data["attributes"])

    # Query GET /api/products/DCB518ASTS06G/attributes
    attr_res = client.get("/api/products/DCB518ASTS06G/attributes")
    assert attr_res.status_code == 200
    assert attr_res.json()["total"] == len(ai_data["attributes"])


def test_api_analyze_ingests_ai_engine_conflict_and_retrieves_conflicts(client):
    """Test that an AI Engine payload with conflicts persists and is queryable via GET /api/products/{id}/conflicts."""
    payload = {
        "product_id": "VALVE-CONFLICT-01",
        "product_name": "High Flow Ball Valve",
        "category": "Valves",
        "manufacturer": "ValveCorp",
        "completeness_score": 85,
        "overall_confidence": 75,
        "review_required": True,
        "attributes": [
            {
                "id": "attr_v01",
                "name": "Operating Pressure",
                "value": "300",
                "unit": "psi",
                "normalized_value": "20.68",
                "normalized_unit": "bar",
                "confidence": 80,
                "status": "conflict",
                "source": {"file": "datasheet.pdf", "page": 2, "field": "table"},
                "evidence": "Rated pressure 300 psi"
            }
        ],
        "conflicts": [
            {
                "attribute_name": "Operating Pressure",
                "source_1": {"file": "datasheet.pdf", "page": 2, "field": "table"},
                "value_1": "300 psi",
                "source_2": {"file": "manual.pdf", "page": 8, "field": "specs"},
                "value_2": "400 psi",
                "resolution_status": "review"
            }
        ],
        "delivery_fields": {}
    }

    res = client.post("/api/analyze", json=payload)
    assert res.status_code == 200

    conf_res = client.get("/api/products/VALVE-CONFLICT-01/conflicts")
    assert conf_res.status_code == 200
    conf_data = conf_res.json()
    assert conf_data["total"] == 1
    assert conf_data["conflicts"][0]["attribute_name"] == "Operating Pressure"
    assert len(conf_data["conflicts"][0]["conflicting_values"]) == 2
    assert conf_data["conflicts"][0]["conflicting_values"][0]["value"] == "300 psi"
    assert conf_data["conflicts"][0]["conflicting_values"][1]["value"] == "400 psi"


def test_adapter_rejects_invalid_ai_payload():
    """Verify that invalid data (e.g. confidence > 100) continues to be properly rejected."""
    bad_payload = {
        "product_id": "BAD-01",
        "product_name": "Bad Product",
        "category": "None",
        "completeness_score": 150,  # Invalid: > 100
        "overall_confidence": 80,
        "review_required": False,
        "attributes": []
    }
    with pytest.raises(Member1ValidationError):
        validate_member1_output(bad_payload)
