from fastapi import APIRouter, UploadFile, File, Form, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, or_, desc
import logging
from typing import List, Optional
import uuid

from database.db import get_db
from models.resume_analysis import ResumeAnalysis
from utils.pdf_parser import parse_pdf, parse_docx, parse_image, PDFParsingError, DocumentParsingError
from services.openai_service import analyze_resume
from rag.embeddings import get_embedding
from utils.security import check_prompt_injection, validate_file_size

logger = logging.getLogger(__name__)

router = APIRouter()

# Supported file extensions and MIME types
SUPPORTED_FILE_TYPES = {
    '.pdf': ['application/pdf'],
    '.docx': ['application/vnd.openxmlformats-officedocument.wordprocessingml.document'],
    '.doc': ['application/msword'],
    '.png': ['image/png'],
    '.jpg': ['image/jpeg'],
    '.jpeg': ['image/jpeg'],
    '.gif': ['image/gif'],
    '.bmp': ['image/bmp'],
    '.tiff': ['image/tiff']
}

def get_file_extension(filename: str) -> str:
    """Extract file extension from filename."""
    return '.' + filename.split('.')[-1].lower() if '.' in filename else ''

def validate_file_type(filename: str, mime_type: str) -> tuple[bool, str]:
    """
    Validate if the file type is supported.
    Returns: (is_valid, error_message)
    """
    ext = get_file_extension(filename)
    
    if ext not in SUPPORTED_FILE_TYPES:
        supported = ', '.join(SUPPORTED_FILE_TYPES.keys())
        return False, f"File type '{ext}' is not supported. Supported types: {supported}"
    
    return True, ""

async def extract_text_from_file(file_bytes: bytes, filename: str) -> str:
    """
    Extract text from uploaded file based on its type.
    Supports PDF, DOCX, and image files.
    """
    ext = get_file_extension(filename)
    
    try:
        if ext == '.pdf':
            logger.info(f"Parsing PDF file: {filename}")
            return parse_pdf(file_bytes)
        elif ext in ['.docx', '.doc']:
            logger.info(f"Parsing Word document: {filename}")
            return parse_docx(file_bytes)
        elif ext in ['.png', '.jpg', '.jpeg', '.gif', '.bmp', '.tiff']:
            logger.info(f"Parsing image file: {filename}")
            return parse_image(file_bytes)
        else:
            raise ValueError(f"Unsupported file type: {ext}")
    except (PDFParsingError, DocumentParsingError) as e:
        raise e
    except Exception as e:
        logger.error(f"Error extracting text from {filename}: {str(e)}")
        raise DocumentParsingError(f"Failed to extract text from file: {str(e)}")

@router.post("/analyze", status_code=status.HTTP_201_CREATED)
async def analyze_endpoint(
    file: UploadFile = File(..., description="Candidate resume file (PDF, DOCX, or image)"),
    job_description: str = Form(..., description="Target job description"),
    db: AsyncSession = Depends(get_db)
):
    """
    Endpoint to upload a resume file (PDF, Word, or image), extract text, evaluate it against 
    a job description, compute vector embeddings, store the result in PostgreSQL, 
    and return the structured JSON analysis.
    """
    # Prompt injection check
    check_prompt_injection(job_description)

    # Validate file type
    if not file.filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No filename provided."
        )
    
    is_valid, error_msg = validate_file_type(file.filename, file.content_type or "")
    if not is_valid:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error_msg
        )

    try:
        file_bytes = await file.read()
        
        # File size check
        validate_file_size(file_bytes, max_mb=10)
        
        logger.info(f"Extracting text from uploaded file: {file.filename}")
        resume_text = await extract_text_from_file(file_bytes, file.filename)
        
    except (PDFParsingError, DocumentParsingError) as pe:
        logger.error(f"File parsing failed: {str(pe)}")
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(pe)
        )
    except Exception as e:
        logger.error(f"Unexpected file read error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to read the uploaded file."
        )

    try:
        logger.info("Evaluating candidate resume alignment via GPT-4o")
        evaluation = await analyze_resume(resume_text, job_description)
        
        # Combine insights and a snippet of resume text for semantic indexing
        text_to_embed = (
            f"Candidate: {evaluation.candidateName}\n"
            f"Match Score: {evaluation.matchScore}/100\n"
            f"Strengths: {', '.join(evaluation.strengths)}\n"
            f"Concerns: {', '.join(evaluation.concerns)}\n"
            f"Reasoning: {evaluation.reasoning}\n"
            f"Resume Text Snippet: {resume_text[:1500]}"
        )
        
        logger.info("Generating vector embedding for semantic search")
        vector_embedding = await get_embedding(text_to_embed)
        
        logger.info("Saving analysis and embeddings to database")
        db_analysis = ResumeAnalysis(
            candidate_name=evaluation.candidateName,
            resume_text=resume_text,
            job_description=job_description,
            match_score=evaluation.matchScore,
            reasoning=evaluation.reasoning,
            strengths=evaluation.strengths,
            concerns=evaluation.concerns,
            interview_questions=evaluation.interviewQuestions,
            embedding=vector_embedding
        )
        
        db.add(db_analysis)
        await db.commit()
        await db.refresh(db_analysis)
        
        return db_analysis.to_dict()

    except Exception as e:
        logger.error(f"Failed to process candidate analysis: {str(e)}")
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An error occurred during resume analysis processing: {str(e)}"
        )

@router.get("/analyses")
async def list_analyses(
    search: Optional[str] = Query(None, description="Search by candidate name, job, or resume content"),
    min_score: Optional[int] = Query(None, ge=0, le=100, description="Minimum match score filter"),
    sort_by: str = Query("date_desc", description="Sort options: date_desc, date_asc, score_desc, score_asc"),
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(10, ge=1, le=100, description="Items per page"),
    db: AsyncSession = Depends(get_db)
):
    """
    List stored candidate evaluations with search, sorting, filtering, and pagination.
    """
    # 1. Base Select query
    stmt = select(ResumeAnalysis)
    count_stmt = select(func.count()).select_from(ResumeAnalysis)

    # 2. Apply search filter
    if search:
        search_filter = or_(
            ResumeAnalysis.candidate_name.ilike(f"%{search}%"),
            ResumeAnalysis.job_description.ilike(f"%{search}%"),
            ResumeAnalysis.resume_text.ilike(f"%{search}%"),
            ResumeAnalysis.reasoning.ilike(f"%{search}%")
        )
        stmt = stmt.where(search_filter)
        count_stmt = count_stmt.where(search_filter)

    # 3. Apply score filter
    if min_score is not None:
        stmt = stmt.where(ResumeAnalysis.match_score >= min_score)
        count_stmt = count_stmt.where(ResumeAnalysis.match_score >= min_score)

    # 4. Apply sorting
    if sort_by == "date_asc":
        stmt = stmt.order_by(ResumeAnalysis.created_at.asc())
    elif sort_by == "score_desc":
        stmt = stmt.order_by(desc(ResumeAnalysis.match_score))
    elif sort_by == "score_asc":
        stmt = stmt.order_by(ResumeAnalysis.match_score.asc())
    else:  # default 'date_desc'
        stmt = stmt.order_by(desc(ResumeAnalysis.created_at))

    # 5. Execute Count Query
    total_count_res = await db.execute(count_stmt)
    total_items = total_count_res.scalar() or 0

    # 6. Apply Pagination
    offset = (page - 1) * limit
    stmt = stmt.offset(offset).limit(limit)

    # 7. Retrieve Items
    results = await db.execute(stmt)
    analyses = results.scalars().all()

    return {
        "items": [analysis.to_dict() for analysis in analyses],
        "total_items": total_items,
        "page": page,
        "limit": limit,
        "total_pages": (total_items + limit - 1) // limit
    }

@router.get("/analyses/{analysis_id}")
async def get_analysis_detail(
    analysis_id: uuid.UUID,
    db: AsyncSession = Depends(get_db)
):
    """
    Retrieve details of a single candidate resume analysis by its UUID.
    """
    stmt = select(ResumeAnalysis).where(ResumeAnalysis.id == analysis_id)
    result = await db.execute(stmt)
    analysis = result.scalar_one_or_none()
    
    if not analysis:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume analysis not found"
        )
        
    return analysis.to_dict()

@router.delete("/analyses/{analysis_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_analysis(
    analysis_id: uuid.UUID,
    db: AsyncSession = Depends(get_db)
):
    """
    Delete a resume analysis by ID.
    """
    stmt = select(ResumeAnalysis).where(ResumeAnalysis.id == analysis_id)
    result = await db.execute(stmt)
    analysis = result.scalar_one_or_none()
    
    if not analysis:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume analysis not found"
        )
        
    await db.delete(analysis)
    await db.commit()
    return None
