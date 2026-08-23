from app.confidence import calculate_completeness, calculate_field_confidence, calculate_overall_confidence
from app.schemas import Attribute, SourceEvidence, Conflict

def test_completeness():
    a1 = Attribute(id="1", name="Weight", value="10", confidence=90, status="verified", source=SourceEvidence(file="f1"), evidence="e1")
    a_many = [Attribute(id=str(i), name=f"Attr{i}", value="v", confidence=90, status="verified", source=SourceEvidence(file="f1"), evidence="e") for i in range(10)]
    
    # completely empty product
    assert calculate_completeness([], core_fields_populated=0) == 0
    # product identity only
    assert calculate_completeness([], core_fields_populated=4) == 50
    # product with 1 attribute
    assert calculate_completeness([a1], core_fields_populated=4) == 55 # 50 + (1/10)*50
    # product with >=10 attributes
    assert calculate_completeness(a_many, core_fields_populated=4) == 100 # 50 + 50

def test_field_confidence():
    assert calculate_field_confidence(90, "verified") == 90
    assert calculate_field_confidence(90, "inferred") == 70
    assert calculate_field_confidence(90, "missing") == 0

def test_overall_confidence():
    a1 = Attribute(id="1", name="Weight", value="10", confidence=90, status="verified", source=SourceEvidence(file="f1"), evidence="e1")
    a2 = Attribute(id="2", name="Height", value="20", confidence=80, status="review", source=SourceEvidence(file="f1"), evidence="e2")
    
    # average confidence is (90 + 80) / 2 = 85
    # proportional penalty for 1 review out of 2 attributes is (1/2)*10 = 5
    # overall is 80
    assert calculate_overall_confidence([a1, a2], []) == 80


def test_overall_confidence_large_document_proportional_penalty():
    # 18 attributes: 16 verified (conf=90), 2 review (conf=50)
    attrs = [
        Attribute(id=f"attr_{i}", name=f"Attr_{i}", value=f"val_{i}", confidence=90, status="verified", source=SourceEvidence(file="f1"), evidence="e")
        for i in range(16)
    ] + [
        Attribute(id="attr_16", name="Material", value="Stainless Steel", confidence=50, status="review", source=SourceEvidence(file="f1"), evidence="e"),
        Attribute(id="attr_17", name="Notes", value="Special revision", confidence=50, status="review", source=SourceEvidence(file="f1"), evidence="e"),
    ]

    # Total 18 attributes. Overall confidence should be in healthy 80-90% range, not crushed to single digits
    score = calculate_overall_confidence(attrs, [])
    assert 80 <= score <= 90
    assert score == 84  # avg ~85.55 - (2/18)*10 (~1.11) = ~84.44 -> 84
