from sqlalchemy import Column, String, Integer, ForeignKey
from sqlalchemy.orm import relationship
from database.database import Base


class Evidence(Base):
    """SQLAlchemy model representing evidence citing where an attribute was extracted from."""
    __tablename__ = "evidence"

    evidence_id = Column(String, primary_key=True, index=True)
    attribute_id = Column(String, ForeignKey("attributes.attribute_id", ondelete="CASCADE"), nullable=False, index=True)
    source_file = Column(String, nullable=False)
    page = Column(Integer, nullable=True)
    evidence_text = Column(String, nullable=True)

    # Relationships
    attribute = relationship("Attribute", back_populates="evidence")
