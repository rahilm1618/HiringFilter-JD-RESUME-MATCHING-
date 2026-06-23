import os
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.orm import declarative_base
from sqlalchemy import text
from dotenv import load_dotenv

load_dotenv()

# Retrieve database URL from environment variables
# If it uses 'postgresql://', rewrite it to use 'postgresql+asyncpg://' for async SQLAlchemy
DATABASE_URL = os.getenv("DATABASE_URL")
if DATABASE_URL and DATABASE_URL.startswith("postgresql://"):
    DATABASE_URL = DATABASE_URL.replace("postgresql://", "postgresql+asyncpg://", 1)

if not DATABASE_URL:
    # Default fallback database URL for local development
    DATABASE_URL = "postgresql+asyncpg://postgres:postgrespassword@localhost:5432/hiring_filter"

# Create async database engine
# echo=True prints SQL queries to console (useful for debugging, can disable in production)
engine = create_async_engine(
    DATABASE_URL,
    echo=False,
    future=True,
    pool_pre_ping=True,  # Check connection health before using it
)

# Async session factory
AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
)

# Base class for SQLAlchemy models
Base = declarative_base()

# FastAPI dependency to yield database sessions
async def get_db():
    """
    Dependency to retrieve a database session.
    Ensures that the session is closed after the request is finished.
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()

# Database initialization function to register pgvector and create tables
async def init_db():
    """
    Database initialization.
    1. Creates pgvector extension if not exists.
    2. Creates all tables registered on the Base metadata.
    """
    async with engine.begin() as conn:
        # Register pgvector extension in PostgreSQL
        await conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector;"))
        
        # Create all tables defined in models
        await conn.run_sync(Base.metadata.create_all)
