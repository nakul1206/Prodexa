from pydantic import BaseModel, Field, field_validator
from typing import List, Optional, Literal, Dict, Any, Union


def _clean_evidence_string(v: Any) -> str:
    if isinstance(v, dict):
        return v.get("snippet") or v.get("source_snippet") or v.get("source_field") or str(v)
    if v is None:
        return ""
    return str(v)


class SourceEvidence(BaseModel):
    file: str
    page: Optional[int] = None
    field: Optional[str] = None


class Attribute(BaseModel):
    id: str
    name: str
    value: str
    unit: Optional[str] = None
    normalized_value: Optional[str] = None
    normalized_unit: Optional[str] = None
    confidence: int = Field(ge=0, le=100)
    status: Literal["verified", "inferred", "review", "conflict", "missing"]
    source: SourceEvidence
    evidence: str

    @field_validator("evidence", mode="before")
    @classmethod
    def validate_evidence(cls, v):
        return _clean_evidence_string(v)


class Conflict(BaseModel):
    attribute_name: str
    source_1: SourceEvidence
    value_1: str
    source_2: SourceEvidence
    value_2: str
    resolution_status: Literal["review", "resolved"]


class EnrichmentRecord(BaseModel):
    field: str
    value: str
    status: Literal["verified", "inferred", "review", "conflict", "missing"]
    confidence: int = Field(ge=0, le=100)
    evidence: str
    source: SourceEvidence

    @field_validator("evidence", mode="before")
    @classmethod
    def validate_evidence(cls, v):
        return _clean_evidence_string(v)


class ProductIntelligence(BaseModel):
    product_id: str
    product_name: str
    category: str
    manufacturer: str
    brand: Optional[str] = None
    completeness_score: int = Field(ge=0, le=100)
    overall_confidence: int = Field(ge=0, le=100)
    attributes: List[Attribute]
    conflicts: List[Conflict]
    review_required: bool
    delivery_fields: Dict[str, EnrichmentRecord] = Field(default_factory=dict)
    extraction_source: Optional[str] = "live"
    latency_sec: Optional[float] = None

