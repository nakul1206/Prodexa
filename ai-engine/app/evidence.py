from typing import Optional
from app.schemas import SourceEvidence

def create_evidence(file: str, page: Optional[int] = None) -> SourceEvidence:
    return SourceEvidence(file=file, page=page)
