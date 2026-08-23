import pytest
import os
from app.delivery_mapper import map_to_delivery_format, validate_delivery_format
from app.schemas import ProductIntelligence, Attribute, SourceEvidence, EnrichmentRecord

def test_delivery_mapper():
    a1 = Attribute(id="1", name="Weight", value="10", normalized_value="10", confidence=90, status="verified", source=SourceEvidence(file="f1"), evidence="e1")
    
    pi = ProductIntelligence(
        product_id="P1",
        product_name="Prod1",
        category="Cat",
        manufacturer="Mfg",
        completeness_score=100,
        overall_confidence=90,
        attributes=[a1],
        conflicts=[],
        review_required=False,
        delivery_fields={
            "SHORT_DESC": EnrichmentRecord(field="SHORT_DESC", value="A short desc", status="inferred", confidence=90, evidence="e", source=SourceEvidence(file="f1"))
        }
    )
    
    expected_cols = ["product_id", "Product Name", "Weight", "ATTRIBUTE_LABEL 1", "ATTRIBUTE_VALUE 1", "SHORT_DESC", "UnknownField"]
    mapped = map_to_delivery_format(pi, expected_cols)
    
    assert mapped["Product Name"] == "Prod1"
    assert mapped["Weight"] == "10"
    assert mapped["ATTRIBUTE_LABEL 1"] == None
    assert mapped["ATTRIBUTE_VALUE 1"] == None
    assert mapped["SHORT_DESC"] == "A short desc"
    assert mapped["UnknownField"] is None

def test_validate_delivery_format():
    expected = ["A", "B"]
    output = {"A": 1, "B": 2}
    assert validate_delivery_format(output, expected) == True
    
    with pytest.raises(ValueError):
        validate_delivery_format({"A": 1}, expected)
