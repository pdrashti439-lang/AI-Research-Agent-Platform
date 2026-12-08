
from app.core.database import engine
from app.db.base import Base
from app.db.models import User, ResearchTask


def initialize_database():
    Base.metadata.create_all(bind=engine)

    print("Database tables created successfully!")
    print("Tables:", list(Base.metadata.tables.keys()))


if __name__ == "__main__":
    initialize_database()
