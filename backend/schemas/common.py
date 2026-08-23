from typing import Optional
from pydantic import BaseModel, ConfigDict


class Source(BaseModel):
    """Source reference for extracted data, pointing to file and optional page number."""
    model_config = ConfigDict(extra="forbid")

    file: str
    page: Optional[int] = None


class ErrorResponse(BaseModel):
    """Standardized error response payload."""
    model_config = ConfigDict(extra="forbid")

    error: str
    code: str
