from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime

class AnalysisResponse(BaseModel):
    id: str
    candidate_name: str
    match_score: int
    reasoning: str
    strengths: List[str]
    concerns: List[str]
    interview_questions: List[str]
    created_at: str

    class Config:
        from_attributes = True

class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, description="The query/question from the recruiter.")

class ChatResponse(BaseModel):
    response: str = Field(..., description="The answer from the AI, grounded in candidate analyses.")
    retrieved_candidates: List[str] = Field(..., description="Names of candidates retrieved to formulate the answer.")
