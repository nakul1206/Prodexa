from typing import List, Optional
from pydantic import BaseModel, ConfigDict, Field
from schemas.common import Source


class ConflictValue(BaseModel):
    """Specific conflicting value with its source and evidence."""
    model_config = ConfigDict(extra="forbid")

    value: str
    unit: Optional[str] = None
    source: Source
    evidence: Optional[str] = None


class Conflict(BaseModel):
    """Conflict information when conflicting values or sources exist for an attribute."""
    model_config = ConfigDict(extra="forbid")

    id: str
    attribute_id: Optional[str] = None
    attribute_name: str
    description: Optional[str] = None
    conflicting_values: List[ConflictValue] = Field(default_factory=list)
    status: Optional[str] = "unresolved"


class ConflictsListResponse(BaseModel):
    """Response containing a list of conflicts for a product."""
    model_config = ConfigDict(extra="forbid")

    product_id: str
    total: int = Field(..., ge=0)
    conflicts: List[Conflict] = Field(default_factory=list)
