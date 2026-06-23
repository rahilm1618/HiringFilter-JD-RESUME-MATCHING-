import asyncio
import os
import sys
from sqlalchemy import text
from dotenv import load_dotenv

# Ensure backend directory is in path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

load_dotenv()

from database.db import engine, Base
# Import the model to register it on Base
from models.resume_analysis import ResumeAnalysis

async def reset_database():
    print("Connecting to database...")
    async with engine.begin() as conn:
        print("Dropping existing resume_analyses table...")
        await conn.execute(text("DROP TABLE IF EXISTS resume_analyses CASCADE;"))
        
        print("Ensuring pgvector extension is enabled...")
        await conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector;"))
        
        print("Creating all tables...")
        await conn.run_sync(Base.metadata.create_all)
        print("Database tables recreated successfully!")

if __name__ == "__main__":
    asyncio.run(reset_database())
