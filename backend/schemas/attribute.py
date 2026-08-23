from typing import List, Optional
from pydantic import BaseModel, ConfigDict, Field
from schemas.enums import AttributeStatus
from schemas.common import Source


class Attribute(BaseModel):
    """Canonical attribute extracted for a product."""
    model_config = ConfigDict(extra="forbid")

    id: str
    name: str
    value: Optional[str] = None
    unit: Optional[str] = None
    normalized_value: Optional[str] = None
    normalized_unit: Optional[str] = None
    confidence: int = Field(..., ge=0, le=100, description="Confidence score between 0 and 100")
    status: AttributeStatus
    source: Source
    evidence: Optional[str] = None


class AttributeUpdateRequest(BaseModel):
    """Payload for updating an existing product attribute."""
    model_config = ConfigDict(extra="forbid")

    value: Optional[str] = None
    unit: Optional[str] = None
    normalized_value: Optional[str] = None
    normalized_unit: Optional[str] = None
    confidence: Optional[int] = Field(None, ge=0, le=100)
    status: Optional[AttributeStatus] = None


class AttributesListResponse(BaseModel):
    """Response containing a list of attributes for a product."""
    model_config = ConfigDict(extra="forbid")

    product_id: str
    total: int = Field(..., ge=0)
    attributes: List[Attribute] = Field(default_factory=list)


class EvidenceItem(BaseModel):
    """Evidence item linking extracted text snippets back to a source."""
    model_config = ConfigDict(extra="forbid")

    attribute_id: Optional[str] = None
    attribute_name: Optional[str] = None
    evidence: str
    source: Source
    confidence: Optional[int] = Field(None, ge=0, le=100)


class EvidenceListResponse(BaseModel):
    """Response containing a list of extracted evidence snippets for a product."""
    model_config = ConfigDict(extra="forbid")

    product_id: str
    total: int = Field(..., ge=0)
    evidence: List[EvidenceItem] = Field(default_factory=list)
