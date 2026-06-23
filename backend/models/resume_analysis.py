import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, Text, JSON, DateTime
from sqlalchemy.dialects.postgresql import UUID
from pgvector.sqlalchemy import Vector
from database.db import Base

class ResumeAnalysis(Base):
    """
    ResumeAnalysis model storing candidate evaluation, parsed resume text,
    OpenAI structured assessment details, and generated vector embeddings for RAG searches.
    """
    __tablename__ = "resume_analyses"

    # UUID primary key
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    
    # Candidate name extracted by LLM or file upload details
    candidate_name = Column(String(255), nullable=False, index=True)
    
    # Original extracted text from PDF resume
    resume_text = Column(Text, nullable=False)
    
    # The target job description text pasted by the recruiter
    job_description = Column(Text, nullable=False)
    
    # AI-generated evaluation fields
    match_score = Column(Integer, nullable=False, index=True)
    reasoning = Column(Text, nullable=False)
    
    # JSON arrays storing lists of strings
    strengths = Column(JSON, nullable=False, default=list)
    concerns = Column(JSON, nullable=False, default=list)
    interview_questions = Column(JSON, nullable=False, default=list)
    
    # pgvector embedding representation of the resume + analysis (384 dimensions for Sentence-Transformers embeddings)
    embedding = Column(Vector(384), nullable=False)
    
    # Creation timestamp
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    def to_dict(self):
        """
        Helper method to serialize the model data to a dictionary.
        Exclude embedding for standard API payloads.
        """
        return {
            "id": str(self.id),
            "candidate_name": self.candidate_name,
            "resume_text": self.resume_text,
            "job_description": self.job_description,
            "match_score": self.match_score,
            "reasoning": self.reasoning,
            "strengths": self.strengths,
            "concerns": self.concerns,
            "interview_questions": self.interview_questions,
            "created_at": self.created_at.isoformat()
        }
