import logging
from typing import List, Tuple
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from models.resume_analysis import ResumeAnalysis
from rag.embeddings import get_embedding

logger = logging.getLogger(__name__)

async def retrieve_relevant_analyses(
    query: str,
    db: AsyncSession,
    limit: int = 3
) -> List[Tuple[ResumeAnalysis, float]]:
    """
    Retrieves the top-k most semantically similar candidate analyses matching the recruiter's query.

    Args:
        query (str): The recruiter's natural language question.
        db (AsyncSession): Database session.
        limit (int): Number of candidate analyses to retrieve.

    Returns:
        List[Tuple[ResumeAnalysis, float]]: A list of tuples containing the candidate analysis model 
        and its computed similarity score (1 - cosine_distance).
    """
    try:
        # 1. Generate embedding for the recruiter's query
        logger.info(f"Generating query embedding for search: '{query}'")
        query_vector = await get_embedding(query)

        # 2. Query DB utilizing pgvector's cosine_distance.
        # Sorting by cosine_distance in ascending order yields the closest matches (lowest distance).
        cosine_dist = ResumeAnalysis.embedding.cosine_distance(query_vector)
        stmt = select(ResumeAnalysis, cosine_dist).order_by(cosine_dist).limit(limit)

        result = await db.execute(stmt)
        rows = result.all()

        retrieved_items = []
        for row in rows:
            analysis_obj, distance = row
            # If distance is None (e.g., empty vector), fallback to 1 (max distance)
            if distance is None:
                distance = 1.0
            
            # Cosine similarity = 1 - cosine_distance
            similarity = 1.0 - distance
            retrieved_items.append((analysis_obj, similarity))

            logger.info(
                f"Retrieved candidate: {analysis_obj.candidate_name} (Similarity: {similarity:.4f})"
            )

        return retrieved_items

    except Exception as e:
        logger.error(f"Error during semantic retrieval: {str(e)}")
        # Return empty list as a safe fallback
        return []
