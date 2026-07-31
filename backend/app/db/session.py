"""
SQLAlchemy Session Management
Database connection and session handling
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import StaticPool
from pathlib import Path
from contextlib import contextmanager
from typing import Generator

from app.db.models import Base


class DatabaseManager:
    """Manages database connections and sessions"""

    def __init__(self, db_url: str = None):
        """
        Initialize database manager

        Args:
            db_url: Database URL (default: sqlite:///backend/validations.db)
        """
        if db_url is None:
            # Default SQLite database in backend directory
            backend_dir = Path(__file__).parent.parent.parent
            db_path = backend_dir / "validations.db"
            db_url = f"sqlite:///{db_path}"

        # Create engine
        # StaticPool for SQLite to avoid threading issues
        self.engine = create_engine(
            db_url,
            connect_args={"check_same_thread": False},
            poolclass=StaticPool,
            echo=False  # Set to True for SQL logging
        )

        # Create session factory
        self.SessionLocal = sessionmaker(
            autocommit=False,
            autoflush=False,
            bind=self.engine
        )

        # Create tables
        self.init_db()

    def init_db(self):
        """Create all tables if they don't exist"""
        Base.metadata.create_all(bind=self.engine)
        print("[OK] Database tables initialized")

    def get_session(self) -> Session:
        """Get a new database session"""
        return self.SessionLocal()

    @contextmanager
    def session_scope(self) -> Generator[Session, None, None]:
        """
        Provide a transactional scope for database operations

        Usage:
            with db_manager.session_scope() as session:
                job = session.query(Job).filter_by(job_id='123').first()
                session.commit()
        """
        session = self.SessionLocal()
        try:
            yield session
            session.commit()
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()

    def close(self):
        """Close database connection"""
        self.engine.dispose()


# Singleton instance
_db_manager = None


def get_db_manager() -> DatabaseManager:
    """Get or create database manager singleton"""
    global _db_manager
    if _db_manager is None:
        _db_manager = DatabaseManager()
    return _db_manager


def get_db_session() -> Generator[Session, None, None]:
    """
    Dependency injection for FastAPI routes

    Usage:
        @router.get("/jobs")
        def get_jobs(db: Session = Depends(get_db_session)):
            jobs = db.query(Job).all()
            return jobs
    """
    db_manager = get_db_manager()
    session = db_manager.get_session()
    try:
        yield session
    finally:
        session.close()
