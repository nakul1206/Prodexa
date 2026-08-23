import pytest
from pydantic import ValidationError
from app.schemas import Attribute, SourceEvidence

def test_valid_attribute():
    attr = Attribute(
        id="a1",
        name="Weight",
        value="10",
        unit="kg",
        confidence=95,
        status="verified",
        source=SourceEvidence(file="test.pdf", page=1),
        evidence="10kg weight"
    )
    assert attr.name == "Weight"

def test_invalid_status():
    with pytest.raises(ValidationError):
        Attribute(
            id="a2",
            name="Weight",
            value="10",
            confidence=95,
            status="invalid_status",
            source=SourceEvidence(file="test.pdf"),
            evidence="10kg"
        )

def test_confidence_range():
    with pytest.raises(ValidationError):
        Attribute(
            id="a3",
            name="Weight",
            value="10",
            confidence=105, # invalid
            status="verified",
            source=SourceEvidence(file="test.pdf"),
            evidence="10kg"
        )
