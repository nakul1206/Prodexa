from sqlalchemy import Column, String, Integer, ForeignKey
from sqlalchemy.orm import relationship
from database.database import Base


class Conflict(Base):
    """SQLAlchemy model representing a data conflict across sources for a product attribute."""
    __tablename__ = "conflicts"

    conflict_id = Column(String, primary_key=True, index=True)
    product_id = Column(String, ForeignKey("products.product_id", ondelete="CASCADE"), nullable=False, index=True)
    attribute_name = Column(String, nullable=False)
    source_1_file = Column(String, nullable=False)
    source_1_page = Column(Integer, nullable=True)
    value_1 = Column(String, nullable=False)
    source_2_file = Column(String, nullable=False)
    source_2_page = Column(Integer, nullable=True)
    value_2 = Column(String, nullable=False)
    resolution_status = Column(String, nullable=False, default="unresolved")

    # Relationships
    product = relationship("Product", back_populates="conflicts")
