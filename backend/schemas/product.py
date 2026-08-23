from typing import List, Optional
from pydantic import BaseModel, ConfigDict, Field
from schemas.attribute import Attribute
from schemas.conflict import Conflict


class Product(BaseModel):
    """Canonical ProductIQ product contract."""
    model_config = ConfigDict(extra="forbid")

    product_id: str
    product_name: str
    category: str
    manufacturer: Optional[str] = None
    brand: Optional[str] = None
    completeness_score: int = Field(..., ge=0, le=100, description="Completeness score between 0 and 100")
    overall_confidence: int = Field(..., ge=0, le=100, description="Overall confidence score between 0 and 100")
    attributes: List[Attribute] = Field(default_factory=list)
    conflicts: List[Conflict] = Field(default_factory=list)
    review_required: bool


class ProductListItem(BaseModel):
    """Summary item for product listings."""
    model_config = ConfigDict(extra="forbid")

    product_id: str
    product_name: str
    category: str
    manufacturer: Optional[str] = None
    brand: Optional[str] = None
    completeness_score: int = Field(..., ge=0, le=100, description="Completeness score between 0 and 100")
    overall_confidence: int = Field(..., ge=0, le=100, description="Overall confidence score between 0 and 100")
    review_required: bool
    total_attributes: Optional[int] = None
    total_conflicts: Optional[int] = None


class ProductListResponse(BaseModel):
    """Response containing a list of products."""
    model_config = ConfigDict(extra="forbid")

    total: int = Field(..., ge=0)
    products: List[ProductListItem] = Field(default_factory=list)


class AnalyzeResponse(BaseModel):
    """Response returned upon successful analysis and ingestion of product data."""
    model_config = ConfigDict(extra="forbid")

    product_id: Optional[str] = None
    status: str = "completed"
    message: Optional[str] = "Product analyzed and stored successfully"
    processed: Optional[int] = None
    failed: Optional[int] = None
    product_ids: Optional[List[str]] = None
    errors: Optional[List[dict]] = None
    is_batch: Optional[bool] = None


