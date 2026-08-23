from sqlalchemy import Column, String, Integer, ForeignKey
from sqlalchemy.orm import relationship
from database.database import Base


class Attribute(Base):
    """SQLAlchemy model representing an extracted attribute for a product."""
    __tablename__ = "attributes"

    attribute_id = Column(String, primary_key=True, index=True)
    product_id = Column(String, ForeignKey("products.product_id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String, nullable=False)
    value = Column(String, nullable=False)
    unit = Column(String, nullable=True)
    normalized_value = Column(String, nullable=True)
    normalized_unit = Column(String, nullable=True)
    confidence = Column(Integer, nullable=False)
    status = Column(String, nullable=False)

    # Relationships
    product = relationship("Product", back_populates="attributes")
    evidence = relationship("Evidence", back_populates="attribute", cascade="all, delete-orphan")
