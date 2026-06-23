import os
import json
import logging
from typing import List
from pydantic import BaseModel, Field
from openai import AsyncOpenAI
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

# Initialize OpenAI client for Groq
api_key = os.getenv("GROQ_API_KEY")
client = None
if api_key:
    client = AsyncOpenAI(api_key=api_key, base_url="https://api.groq.com/openai/v1")
else:
    logger.warning("GROQ_API_KEY environment variable is not set.")

# Step 6: Pydantic Schema for strict validation
class ResumeEvaluation(BaseModel):
    candidateName: str = Field(
        default="Unknown Candidate",
        description="The candidate's full name extracted from the resume."
    )
    matchScore: int = Field(
        ...,
        ge=0,
        le=100,
        description="Evaluation score between 0 and 100 representing job description alignment."
    )
    reasoning: str = Field(
        ...,
        description="A concise summary of the reasoning behind the match score."
    )
    strengths: List[str] = Field(
        ...,
        description="Key technical skills, relevant projects, and experiences aligning with the job description."
    )
    concerns: List[str] = Field(
        ...,
        description="Gaps in skills, lack of required experience level, framework mismatches, or concerns."
    )
    interviewQuestions: List[str] = Field(
        ...,
        description="3 to 5 targeted technical or behavioral interview questions specifically generated for this candidate."
    )

# Fallback response to prevent crashes if OpenAI calls fail entirely
FALLBACK_RESPONSE = ResumeEvaluation(
    candidateName="Parsing Failed",
    matchScore=0,
    reasoning="System was unable to perform AI analysis. Fallback response generated.",
    strengths=["Could not determine strengths due to API or parsing error."],
    concerns=["Could not determine concerns due to API or parsing error."],
    interviewQuestions=["Could not generate questions."]
)

# Step 7: System prompt design for candidate analysis
SYSTEM_PROMPT = """
You are an expert technical recruiter. Your task is to perform a rigorous evaluation of a candidate's resume against a provided job description.
Analyze the candidate's alignment in terms of:
1. Technical skills (languages, databases, tools)
2. Project relevance and impact
3. Quality and depth of experience
4. Alignment with required frameworks (e.g. React, FastAPI, etc.)
5. Overall domain fit

You must return a valid JSON object matching this schema exactly:
{
  "candidateName": "Full Name",
  "matchScore": number,
  "reasoning": "Reasoning summary",
  "strengths": ["strength 1", "strength 2"],
  "concerns": ["concern 1", "concern 2"],
  "interviewQuestions": ["question 1", "question 2"]
}

Rules:
- Keep the reasoning concise and factual.
- The match score should be a realistic percentage reflecting alignment (0 to 100).
- Do not output any markdown code blocks, backticks, or explanation surrounding the JSON. Return only the JSON object.
"""

async def analyze_resume(resume_text: str, job_description: str) -> ResumeEvaluation:
    """
    Calls OpenAI GPT-4o to analyze candidate resume against job description.
    Includes retry once mechanism and structured fallback on total failure.
    """
    if not client:
        logger.error("OpenAI client not initialized (missing API key). Returning fallback.")
        return FALLBACK_RESPONSE

    user_message = f"CANDIDATE RESUME TEXT:\n{resume_text}\n\nTARGET JOB DESCRIPTION:\n{job_description}"
    
    # Retry loop (Try once, retry once)
    max_attempts = 2
    for attempt in range(1, max_attempts + 1):
        try:
            logger.info(f"Sending analysis request to OpenAI (Attempt {attempt}/{max_attempts})")
            
            # Using llama3-70b-8192 with response_format JSON Object
            response = await client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": user_message}
                ],
                response_format={"type": "json_object"},
                temperature=0.2, # Lower temperature for deterministic outputs
            )
            
            content = response.choices[0].message.content
            if not content:
                raise ValueError("Received empty content from OpenAI API.")
            
            # Parse and validate the response against our Pydantic model
            parsed_data = json.loads(content)
            
            # Pydantic validation
            evaluation = ResumeEvaluation(**parsed_data)
            return evaluation

        except Exception as e:
            logger.warning(f"Attempt {attempt} failed during OpenAI evaluation: {str(e)}")
            if attempt == max_attempts:
                logger.error("All attempts to analyze resume failed. Returning fallback evaluation.")
                # We return the fallback evaluation instead of raising to guarantee no frontend crash.
                return FALLBACK_RESPONSE
            
    return FALLBACK_RESPONSE
