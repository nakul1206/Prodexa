from datetime import datetime, timezone
from sqlalchemy import Column, String, Integer, Boolean, DateTime
from sqlalchemy.orm import relationship
from database.database import Base


class Product(Base):
    """SQLAlchemy model representing a product entity."""
    __tablename__ = "products"

    product_id = Column(String, primary_key=True, index=True)
    product_name = Column(String, nullable=False)
    category = Column(String, nullable=False)
    manufacturer = Column(String, nullable=True)
    brand = Column(String, nullable=True)
    completeness_score = Column(Integer, nullable=False)
    overall_confidence = Column(Integer, nullable=False)
    review_required = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime, nullable=False, default=lambda: datetime.now(timezone.utc))

    # Relationships
    attributes = relationship("Attribute", back_populates="product", cascade="all, delete-orphan")
    conflicts = relationship("Conflict", back_populates="product", cascade="all, delete-orphan")
