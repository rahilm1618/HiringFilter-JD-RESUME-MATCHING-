import os
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

from database.db import init_db
from routes.analyze import router as analyze_router
from routes.chat import router as chat_router
from fastapi.responses import JSONResponse

load_dotenv()

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Initialize the database (register pgvector extension and create tables)
    logger.info("Initializing database tables and extensions...")
    try:
        await init_db()
        logger.info("Database initialized successfully.")
    except Exception as e:
        logger.error(f"Critical error initializing database: {str(e)}")
    
    yield
    # Shutdown: Add cleanup actions here if necessary

app = FastAPI(
    title="Hiring Filter API",
    description="API for parsing resumes, matching candidates, and querying via RAG",
    version="1.0.0",
    lifespan=lifespan
)

@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """
    Centralized exception handler to prevent internal tracebacks from leaking.
    """
    logger.error(f"Unhandled error in request: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"detail": "An unexpected server error occurred. Please contact administrator."}
    )

# CORS configuration
# Configure allowed origins using environment variables in production
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Adjust as needed
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include Routers
app.include_router(analyze_router, prefix="/api", tags=["Analysis"])
app.include_router(chat_router, prefix="/api", tags=["Chat"])

@app.get("/")
async def root():
    return {"message": "Hiring Filter API is running"}
