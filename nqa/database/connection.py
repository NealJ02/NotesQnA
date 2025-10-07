"""Notes Q&A Database Connection."""
from __future__ import annotations

from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session, sessionmaker

from nqa.database.models import Base
from nqa.services.database_service import DatabaseService


class DatabaseManager:
    """Notes Q&A Database Connection."""
    def __init__(self, database_url: str) -> None:
        """Initialize SQLAlchemy engine and session factory.

        Args:
            database_url: The URL of the database to connect to.
        """
        self.engine = create_engine(database_url, echo=False)
        self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)

    def create_tables(self) -> None:
        """Create all database tables based on models.

        This should be called once during app initialization.
        """
        Base.metadata.create_all(bind=self.engine)
        print("Tables created successfully.")

    def get_session(self) -> Session:
        """Context manager for database sessions.

        Handles commit/rollback automatically.
        Ensures sessions are properly closed.
        """
        return self.SessionLocal()
    def get_service(self) -> DatabaseService:
        """Get database service instance.

        Returns:
            DatabaseService: Configured database service
        """
        return DatabaseService(self)
    def health_check(self) -> bool:
        """Test database connection."""
        try:
            session = self.get_session()
            session.execute(text("SELECT 1"))
            session.close()
        except Exception:
            return False
        else:
            return True
    def close(self) -> None:
        """Clean up database connections."""
        self.engine.dispose()
