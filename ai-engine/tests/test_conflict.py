from app.conflict import detect_conflicts
from app.schemas import Attribute, SourceEvidence

def test_detect_conflicts():
    a1 = Attribute(id="1", name="Weight", value="10", normalized_value="10", confidence=90, status="verified", source=SourceEvidence(file="f1"), evidence="e1")
    a2 = Attribute(id="2", name="Weight", value="15", normalized_value="15", confidence=90, status="verified", source=SourceEvidence(file="f2"), evidence="e2")
    
    conflicts = detect_conflicts([a1, a2])
    
    assert len(conflicts) == 1
    assert conflicts[0].attribute_name == "Weight"
    assert conflicts[0].value_1 == "10"
    assert conflicts[0].value_2 == "15"
    assert a1.status == "conflict"
    assert a2.status == "conflict"

def test_no_conflicts():
    a1 = Attribute(id="1", name="Weight", value="10", normalized_value="10", confidence=90, status="verified", source=SourceEvidence(file="f1"), evidence="e1")
    a2 = Attribute(id="2", name="Weight", value="10", normalized_value="10", confidence=90, status="verified", source=SourceEvidence(file="f2"), evidence="e2")
    
    conflicts = detect_conflicts([a1, a2])
    
    assert len(conflicts) == 0
