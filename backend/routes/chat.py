import os
import logging
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from openai import AsyncOpenAI
from dotenv import load_dotenv

from database.db import get_db
from schemas.validation import ChatRequest, ChatResponse
from rag.retriever import retrieve_relevant_analyses
from utils.security import check_prompt_injection

load_dotenv()

logger = logging.getLogger(__name__)

router = APIRouter()

# Initialize OpenAI/Groq Client
openai_api_key = os.getenv("OPENAI_API_KEY")
groq_api_key = os.getenv("GROQ_API_KEY")
client = None
chat_model = "gpt-4o"

if openai_api_key:
    client = AsyncOpenAI(api_key=openai_api_key)
    chat_model = "gpt-4o"
    logger.info("Using OpenAI client for RAG chat.")
elif groq_api_key:
    client = AsyncOpenAI(api_key=groq_api_key, base_url="https://api.groq.com/openai/v1")
    chat_model = "llama-3.3-70b-versatile"
    logger.info("Using Groq client for RAG chat.")
else:
    logger.warning("Neither OPENAI_API_KEY nor GROQ_API_KEY is set for RAG chat.")

# Prompt template grounding AI in retrieved context
RAG_SYSTEM_PROMPT = """
You are a helpful and professional AI hiring assistant. Your goal is to help recruiters query their candidate database.
You are given a recruiter's question and a set of candidate evaluations retrieved from the database.

RETIREVED CANDIDATE CONTEXT:
{context}

RECRUITER QUESTION:
{question}

Instructions:
1. Answer the recruiter's question truthfully, objectively, and concisely.
2. Rely ONLY on the candidate details provided in the RETRIEVED CANDIDATE CONTEXT.
3. Do not make up candidates, scores, or achievements not explicitly stated in the context.
4. If the context does not contain enough information to answer the question, state: "I couldn't find any candidate evaluations matching that query in our database."
"""

@router.post("/chat", response_model=ChatResponse)
async def chat_endpoint(
    request: ChatRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Endpoint for RAG queries. It embeds the user question, performs similarity search
    via pgvector, grabs context, and responds using GPT-4o.
    """
    # Prompt injection check
    check_prompt_injection(request.message)

    if not client:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="AI client not initialized (missing API keys)."
        )

    try:
        # 1. Retrieve the top 3 relevant candidate evaluations
        retrieved_results = await retrieve_relevant_analyses(request.message, db, limit=3)
        
        if not retrieved_results:
            return ChatResponse(
                response="I couldn't find any candidate evaluations in our database to answer your question.",
                retrieved_candidates=[]
            )

        # 2. Build the context string
        context_blocks = []
        retrieved_candidates = []
        
        for idx, (analysis, similarity) in enumerate(retrieved_results, 1):
            retrieved_candidates.append(analysis.candidate_name)
            block = (
                f"Candidate {idx}: {analysis.candidate_name}\n"
                f"Match Score: {analysis.match_score}%\n"
                f"Reasoning: {analysis.reasoning}\n"
                f"Strengths: {', '.join(analysis.strengths)}\n"
                f"Concerns: {', '.join(analysis.concerns)}\n"
                f"Interview Questions: {', '.join(analysis.interview_questions)}\n"
                f"---"
            )
            context_blocks.append(block)
            
        context_str = "\n\n".join(context_blocks)
        
        # 3. Call OpenAI with context
        messages = [
            {
                "role": "system",
                "content": RAG_SYSTEM_PROMPT.format(
                    context=context_str,
                    question=request.message
                )
            },
            {
                "role": "user",
                "content": request.message
            }
        ]

        logger.info(f"Generating grounded response using {chat_model}")
        res = await client.chat.completions.create(
            model=chat_model,
            messages=messages,
            temperature=0.2, # Low temperature for accurate retrieval synthesis
        )
        
        ai_response = res.choices[0].message.content or "No response generated."
        
        return ChatResponse(
            response=ai_response.strip(),
            retrieved_candidates=list(set(retrieved_candidates))
        )

    except Exception as e:
        logger.error(f"Error in chat endpoint: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An error occurred while processing the chat: {str(e)}"
        )
