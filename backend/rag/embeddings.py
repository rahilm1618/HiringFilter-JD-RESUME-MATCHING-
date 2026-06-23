import os
import logging
import asyncio
from typing import List
from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer

load_dotenv()

logger = logging.getLogger(__name__)

# Initialize local SentenceTransformer model
logger.info("Initializing local SentenceTransformer model 'all-MiniLM-L6-v2'...")
try:
    # This downloads a ~90MB model file on first run and caches it locally
    model = SentenceTransformer("all-MiniLM-L6-v2")
    logger.info("SentenceTransformer model loaded successfully.")
except Exception as e:
    logger.error(f"Failed to load SentenceTransformer model: {str(e)}")
    model = None

# =====================================================================
# CONCEPT EXPLANATIONS:
# 1. Semantic Search: Search by conceptual meaning rather than keyword matching.
# 2. Vector Embeddings: Numerical vectors representing textual concepts (384 dims).
# =====================================================================

async def get_embedding(text: str) -> List[float]:
    """
    Generates a 384-dimension embedding for the given text using local Sentence-Transformers.
    """
    cleaned_text = text.replace("\n", " ").strip()
    if not cleaned_text:
        return [0.0] * 384

    if model is None:
        logger.error("SentenceTransformer model not initialized. Returning zero vector.")
        return [0.0] * 384

    try:
        # Run encoding in a separate thread to prevent blocking the async event loop
        loop = asyncio.get_event_loop()
        embedding = await loop.run_in_executor(
            None, 
            lambda: model.encode(cleaned_text).tolist()
        )
        return embedding
    except Exception as e:
        logger.error(f"Error generating embedding: {str(e)}")
        raise e
