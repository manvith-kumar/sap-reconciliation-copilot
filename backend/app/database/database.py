from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker


# ============================================================
# PATH CONFIGURATION
# ============================================================

# database.py is located at:
#
# backend/
#   app/
#     database/
#       database.py
#
# parents[0] = database
# parents[1] = app
# parents[2] = backend

BASE_DIR = Path(__file__).resolve().parents[2]

DATA_DIR = BASE_DIR / "data"

# Create the data directory if it does not exist
DATA_DIR.mkdir(parents=True, exist_ok=True)

DATABASE_FILE = DATA_DIR / "sap_reconciliation.db"

DATABASE_URL = f"sqlite:///{DATABASE_FILE}"


# ============================================================
# DATABASE ENGINE
# ============================================================

engine = create_engine(
    DATABASE_URL,
    connect_args={
        "check_same_thread": False
    },
    echo=False,
)


# ============================================================
# DATABASE SESSION
# ============================================================

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)


# ============================================================
# BASE MODEL
# ============================================================

class Base(DeclarativeBase):
    pass


# ============================================================
# DATABASE SESSION DEPENDENCY
# ============================================================

def get_db():
    """
    Creates a database session for an API request.

    The session is automatically closed after use.
    """

    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


# ============================================================
# INITIALIZE DATABASE
# ============================================================

def init_database():
    """
    Creates all tables defined in models.py.
    """

    # Import models here so SQLAlchemy knows about them.
    from app.database import models

    Base.metadata.create_all(bind=engine)


# ============================================================
# RESET DATABASE
# ============================================================

def reset_database():
    """
    Deletes all tables and recreates them.

    Useful during development when we want to
    completely rebuild our mock SAP database.
    """

    from app.database import models

    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)


# ============================================================
# DATABASE PATH
# ============================================================

def get_database_path() -> str:
    """
    Returns the absolute path of the SQLite database.
    """

    return str(DATABASE_FILE)