import io
import logging
import pdfplumber
from PIL import Image
import pytesseract
from docx import Document

logger = logging.getLogger(__name__)

class PDFParsingError(Exception):
    """Custom exception raised when PDF parsing fails."""
    pass

class DocumentParsingError(Exception):
    """Custom exception raised when document parsing fails."""
    pass

def parse_pdf(file_bytes: bytes) -> str:
    """
    Parses a PDF from a bytes stream and extracts its text.

    Args:
        file_bytes (bytes): The raw content of the uploaded PDF file.

    Returns:
        str: The extracted, cleaned text from the PDF.

    Raises:
        PDFParsingError: If the PDF is corrupted, empty, or cannot be parsed.
    """
    try:
        # Load the bytes stream into a file-like object
        file_stream = io.BytesIO(file_bytes)
        
        extracted_text_blocks = []
        
        # Open the PDF using pdfplumber
        with pdfplumber.open(file_stream) as pdf:
            # Verify the PDF has pages
            if not pdf.pages:
                raise PDFParsingError("The uploaded PDF contains no pages.")
                
            # Iterate through each page and extract text
            for page_num, page in enumerate(pdf.pages, start=1):
                page_text = page.extract_text()
                if page_text:
                    # Strip extra trailing whitespaces and add to list
                    extracted_text_blocks.append(page_text.strip())
                else:
                    logger.warning(f"No text extracted from page {page_num}. Page may be scanned or empty.")
        
        # Join extracted text block with page breaks
        full_text = "\n\n--- Page Break ---\n\n".join(extracted_text_blocks)
        
        # Verify that we actually managed to extract some text
        if not full_text.strip():
            raise PDFParsingError(
                "Could not extract any text from the PDF. The file may be image-only (scanned) or secured."
            )
            
        return full_text.strip()

    except pdfplumber.pdfminer.pdfparser.PDFSyntaxError as e:
        logger.error(f"Failed to parse PDF due to syntax/corruption issues: {e}")
        raise PDFParsingError("The uploaded file is not a valid PDF or is corrupted.") from e
        
    except Exception as e:
        if not isinstance(e, PDFParsingError):
            logger.error(f"Unexpected error while extracting PDF text: {e}")
            raise PDFParsingError(f"An unexpected error occurred during PDF text extraction: {str(e)}") from e
        raise e

def parse_docx(file_bytes: bytes) -> str:
    """
    Parses a DOCX (Word) document from a bytes stream and extracts its text.

    Args:
        file_bytes (bytes): The raw content of the uploaded DOCX file.

    Returns:
        str: The extracted text from the Word document.

    Raises:
        DocumentParsingError: If the document is corrupted or cannot be parsed.
    """
    try:
        # Load the bytes stream into a file-like object
        file_stream = io.BytesIO(file_bytes)
        
        # Open the DOCX file
        document = Document(file_stream)
        
        if not document.paragraphs:
            raise DocumentParsingError("The uploaded Word document contains no text.")
        
        # Extract text from all paragraphs
        extracted_text_blocks = []
        for para in document.paragraphs:
            if para.text.strip():
                extracted_text_blocks.append(para.text.strip())
        
        # Join paragraphs with line breaks
        full_text = "\n\n".join(extracted_text_blocks)
        
        # Verify that we extracted some text
        if not full_text.strip():
            raise DocumentParsingError(
                "Could not extract any text from the Word document. The file may be empty or corrupted."
            )
        
        return full_text.strip()
    
    except DocumentParsingError as e:
        logger.error(f"Word document parsing failed: {str(e)}")
        raise e
    except Exception as e:
        logger.error(f"Unexpected error while extracting DOCX text: {e}")
        raise DocumentParsingError(f"Failed to parse the Word document: {str(e)}") from e

def parse_image(file_bytes: bytes) -> str:
    """
    Extracts text from an image using OCR (Optical Character Recognition).

    Args:
        file_bytes (bytes): The raw content of the uploaded image file.

    Returns:
        str: The extracted text from the image.

    Raises:
        DocumentParsingError: If the image is invalid or OCR fails.
    """
    try:
        # Load the bytes stream into an image
        file_stream = io.BytesIO(file_bytes)
        image = Image.open(file_stream)
        
        # Verify the image can be opened
        image.verify()
        
        # Reopen the image after verify (verify closes the file)
        file_stream.seek(0)
        image = Image.open(file_stream)
        
        logger.info(f"Extracted image: {image.format} ({image.size[0]}x{image.size[1]})")
        
        # Use pytesseract to extract text from the image
        extracted_text = pytesseract.image_to_string(image)
        
        # Verify that we extracted some text
        if not extracted_text.strip():
            raise DocumentParsingError(
                "Could not extract any text from the image. The image may not contain readable text."
            )
        
        return extracted_text.strip()
    
    except DocumentParsingError as e:
        logger.error(f"Image parsing failed: {str(e)}")
        raise e
    except Exception as e:
        logger.error(f"Unexpected error while extracting image text: {e}")
        raise DocumentParsingError(f"Failed to parse the image: {str(e)}") from e
