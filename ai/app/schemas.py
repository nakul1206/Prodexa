from pydantic import BaseModel, Field
from typing import List, Optional, Literal, Dict, Any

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

class ProductIntelligence(BaseModel):
    product_id: str
    product_name: str
    category: str
    manufacturer: str
    completeness_score: int = Field(ge=0, le=100)
    overall_confidence: int = Field(ge=0, le=100)
    attributes: List[Attribute]
    conflicts: List[Conflict]
    review_required: bool
    delivery_fields: Dict[str, EnrichmentRecord] = Field(default_factory=dict)

