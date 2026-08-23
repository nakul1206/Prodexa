from app.pipeline import process_product, generate_product_id
import json

def test_generate_product_id():
    pid1 = generate_product_id("file.pdf", "PN-123")
    pid2 = generate_product_id("file.pdf", "PN-123")
    pid3 = generate_product_id("other.pdf", "PN-123")
    
    assert pid1 == pid2
    assert pid1 != pid3

def test_process_product_pipeline(monkeypatch):
    # Mocking gemini extraction to avoid dependency on real API
    def mock_extract(content):
        return {
            "product_id": "MOCK-123",
            "product_name": "Mock Product",
            "category": "Mock Category",
            "manufacturer": "Mock Manufacturer",
            "attributes": [
                {
                    "name": "Weight",
                    "value": "10.5",
                    "unit": "kg",
                    "evidence": "Weight: 10.5 kg"
                }
            ],
            "descriptions": {
                "SHORT_DESC": "Mock short desc"
            },
            "features": [
                "Mock feature 1"
            ]
        }
    
    monkeypatch.setattr("app.pipeline.extract_with_gemini", mock_extract)
    
    result = process_product({"Mfg_Part_Num": "123", "Part_Desc": "Desc"}, "test.csv", ["Weight"])
    
    assert result.product_id == "MOCK-123"
    assert result.product_name == "Mock Product"
    assert len(result.attributes) == 1
    assert result.attributes[0].name == "Weight"
    assert result.attributes[0].normalized_value == "10.5"
    assert "SHORT_DESC" in result.delivery_fields
    assert result.delivery_fields["SHORT_DESC"].value == "Mock short desc"
    assert result.delivery_fields["SHORT_DESC"].source.field == "Part_Desc"
    assert result.delivery_fields["SHORT_DESC"].evidence == "Desc"
    assert "ITEM_FEATURES_1" in result.delivery_fields
    assert result.delivery_fields["ITEM_FEATURES_1"].source.field == "Part_Desc"
    assert result.delivery_fields["ITEM_FEATURES_1"].evidence == "Desc"
    
    # Assert missing fields remain empty, not fabricated
    assert "LONG_DESC1" not in result.delivery_fields
    
    assert result.completeness_score == 55
    assert result.overall_confidence > 0


def test_process_product_with_dict_evidence(monkeypatch):
    """Test that dict-shaped evidence from Gemini does not raise ValidationError and converts to string."""
    def mock_extract(content):
        return {
            "product_id": "CP-450",
            "product_name": "Centrifugal Pump CP-450",
            "category": "Pumps",
            "manufacturer": "FlowTech",
            "attributes": [
                {
                    "name": "Model",
                    "value": "CP-450",
                    "unit": None,
                    "evidence": {
                        "source_field": "full_text",
                        "snippet": "Model: CP-450",
                    },
                },
                {
                    "name": "Flow Rate",
                    "value": "450",
                    "unit": "L/min",
                    "evidence": {
                        "source_field": "full_text",
                        "source_snippet": "Flow rate: 450 L/min",
                    },
                },
            ],
            "descriptions": {
                "SHORT_DESC": {
                    "value": "Centrifugal Pump CP-450 description",
                    "source_field": "full_text",
                    "source_snippet": "Model: CP-450",
                }
            },
            "features": [
                {
                    "value": "Feature 1",
                    "source_field": "full_text",
                    "source_snippet": "Feature 1 snippet",
                }
            ],
        }

    monkeypatch.setattr("app.pipeline.extract_with_gemini", mock_extract)

    result = process_product(
        {"filename": "CP450_TechSpec_Rev3.pdf", "full_text": "Model: CP-450"},
        "CP450_TechSpec_Rev3.pdf",
    )

    assert result.product_id == "CP-450"
    assert len(result.attributes) == 2
    assert isinstance(result.attributes[0].evidence, str)
    assert result.attributes[0].evidence == "Model: CP-450"
    assert isinstance(result.attributes[1].evidence, str)
    assert result.attributes[1].evidence == "Flow rate: 450 L/min"
    assert isinstance(result.delivery_fields["SHORT_DESC"].evidence, str)
    assert result.delivery_fields["SHORT_DESC"].evidence == "Model: CP-450"


def test_manufacturer_resolution_and_distributor_fallback(monkeypatch):
    """
    Test that when Gemini extracts a true manufacturer from description/brand, that is used;
    and when Gemini returns None/empty, it falls back to Part_Manuf (distributor) as a last resort.
    """
    # Case 1: Gemini correctly identifies true manufacturer "3M" from description
    def mock_extract_identified(content):
        return {
            "product_id": "3MABR-7100075678",
            "product_name": "3M 775L Stikit Film P150",
            "category": "Abrasives",
            "manufacturer": "3M",
            "attributes": [],
            "descriptions": {},
            "features": [],
        }

    monkeypatch.setattr("app.pipeline.extract_with_gemini", mock_extract_identified)

    source_row_1 = {
        "Mfg_Part_Num": "3MABR-7100075678",
        "Part_Desc": "3M 775L Stikit Film P150 - Cubitron II 50 Disc/Box",
        "Part_Manuf": "Jam Industrial Supply LLC (JAMIN)",
    }
    result_1 = process_product(source_row_1, "test.csv")
    assert result_1.manufacturer == "3M"

    # Case 2: Gemini returns None/empty manufacturer -> falls back to Part_Manuf (distributor)
    def mock_extract_empty_manuf(content):
        return {
            "product_id": "GENERIC-001",
            "product_name": "Generic Item",
            "category": "Supplies",
            "manufacturer": None,
            "attributes": [],
            "descriptions": {},
            "features": [],
        }

    monkeypatch.setattr("app.pipeline.extract_with_gemini", mock_extract_empty_manuf)

    source_row_2 = {
        "Mfg_Part_Num": "GENERIC-001",
        "Part_Desc": "Generic unbranded sanding block",
        "Part_Manuf": "Distributor X Corp",
    }
    result_2 = process_product(source_row_2, "test.csv")
    assert result_2.manufacturer == "Distributor X Corp"
