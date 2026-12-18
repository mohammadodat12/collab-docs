"""Database connection.

Reads DATABASE_URL from the environment. If it is not set, we use a local
SQLite file, so the app runs on a laptop with no setup.
"""
import os

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///./collab_docs.db")

# Some hosts give a URL that starts with "postgres://".
# SQLAlchemy only accepts "postgresql://", so we fix it here.
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql://", 1)

# SQLite needs this flag because FastAPI handles requests on several threads.
connect_args = {}
if DATABASE_URL.startswith("sqlite"):
    connect_args = {"check_same_thread": False}

# pool_pre_ping: test a connection before using it. The hosted Postgres goes to
# sleep when idle and drops connections; this replaces a dead one automatically.
engine = create_engine(DATABASE_URL, connect_args=connect_args, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False)
Base = declarative_base()
