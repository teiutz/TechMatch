"""Initialize the TechMatch database schema."""

from backend.app.database import Base, engine
from backend.app.models import Product, UserSession, Interaction


def init_db() -> None:
    Base.metadata.create_all(bind=engine)
