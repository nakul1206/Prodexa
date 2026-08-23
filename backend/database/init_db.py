import sys
from pathlib import Path

# Add backend directory to sys.path if executed directly
backend_dir = Path(__file__).resolve().parent.parent
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))

from database.database import Base, engine
from models.product import Product
from models.attribute import Attribute
from models.evidence import Evidence
from models.conflict import Conflict


def init_db():
    """Create all database tables based on SQLAlchemy models."""
    print("Creating all database tables in SQLite database...")
    Base.metadata.create_all(bind=engine)
    print("Database tables created successfully.")


if __name__ == "__main__":
    init_db()
