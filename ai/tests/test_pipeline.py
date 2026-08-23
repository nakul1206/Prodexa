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
