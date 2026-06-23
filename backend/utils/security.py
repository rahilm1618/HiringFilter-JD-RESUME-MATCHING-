import logging
import re
from fastapi import HTTPException, status

logger = logging.getLogger(__name__)

# List of common prompt injection patterns
INJECTION_KEYWORDS = [
    r"ignore\s+(?:all\s+)?previous\s+instructions",
    r"ignore\s+above\s+instructions",
    r"system\s+override",
    r"you\s+are\s+now\s+a\s+different\s+ai",
    r"prompt\s+leak",
    r"output\s+the\s+system\s+prompt",
    r"bypass\s+restrictions",
    r"disregard\s+prior\s+rules"
]

def check_prompt_injection(text: str) -> None:
    """
    Scans input text for potential prompt injection patterns.
    Raises HTTPException 400 if potential injection is detected.
    """
    if not text:
        return

    text_lower = text.lower()
    for pattern in INJECTION_KEYWORDS:
        if re.search(pattern, text_lower):
            logger.warning(f"Potential prompt injection detected: {pattern}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Security alert: Unsafe or prohibited input pattern detected."
            )

def validate_file_size(file_bytes: bytes, max_mb: int = 10) -> None:
    """
    Validates that the file size does not exceed the allowed threshold.
    """
    max_bytes = max_mb * 1024 * 1024
    if len(file_bytes) > max_bytes:
        logger.warning(f"File upload size ({len(file_bytes)} bytes) exceeds limit of {max_mb}MB")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File exceeds maximum size limit of {max_mb}MB."
        )
