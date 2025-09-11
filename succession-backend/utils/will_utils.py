from typing import Dict, List, Any
import os
import json
import base64
import PyPDF2
import fitz  # PyMuPDF

from utils.llm_utils import get_openai_response, get_openai_response_vision


def extract_text_from_pdf(pdf_path: str) -> str:
    """
    Extract text from PDF file using PyPDF2.

    Args:
        pdf_path (str): Path to the PDF file

    Returns:
        str: Extracted text from the PDF
    """
    try:
        with open(pdf_path, "rb") as file:
            pdf_reader = PyPDF2.PdfReader(file)
            text = ""
            for page in pdf_reader.pages:
                text += page.extract_text() + "\n"
            return text.strip()

    except Exception as e:
        return f"Error extracting text from PDF: {str(e)}"


def pdf_to_images(pdf_path: str) -> List[str]:
    """
    Convert PDF pages to base64 encoded images using PyMuPDF.

    Args:
        pdf_path (str): Path to the PDF file

    Returns:
        List[str]: List of base64 encoded images
    """
    try:
        # Open PDF with PyMuPDF
        pdf_document = fitz.open(pdf_path)
        base64_images = []

        # Convert each page to image
        for page_num in range(pdf_document.page_count):
            page = pdf_document[page_num]

            # Render page as image with high resolution
            mat = fitz.Matrix(
                3.0, 3.0
            )  # 3x zoom for better quality (equivalent to 300 DPI)
            pix = page.get_pixmap(matrix=mat)

            # Convert to PNG bytes
            img_bytes = pix.tobytes("png")

            # Convert to base64
            img_base64 = base64.b64encode(img_bytes).decode("utf-8")
            base64_images.append(img_base64)

        pdf_document.close()
        return base64_images

    except Exception as e:
        raise Exception(f"Error converting PDF to images: {str(e)}")


def extract_text_from_images(pdf_path: str) -> str:
    """
    Extract text from PDF by converting to images and using OpenAI vision model.

    Args:
        pdf_path (str): Path to the PDF file

    Returns:
        str: Extracted text from the images
    """
    try:
        # Convert PDF to images
        base64_images = pdf_to_images(pdf_path)
        print(f"number of imges extracted: {len(base64_images)}")

        if not base64_images:
            return "No images extracted from PDF"

        # Prepare prompts
        system_prompt = "You are an expert at reading and transcribing legal documents, especially wills and testaments. Extract all text from the provided images accurately, maintaining the original structure and formatting as much as possible."

        text_prompt = f"Please extract all text from these {len(base64_images)} pages of a will document. Maintain the original structure and formatting. Provide the complete text transcription."

        # Call OpenAI vision API using convenience function
        extracted_text = get_openai_response_vision(
            text_prompt=text_prompt,
            base64_images=base64_images,
            system_prompt=system_prompt,
            model="gpt-4.1",
            image_detail="high",
        )

        return extracted_text

    except Exception as e:
        return f"Error extracting text from images: {str(e)}"


def extract_items(pdf_path: str) -> Dict[str, Any]:
    """
    Extract dispositions from a will PDF document using OpenAI inference.
    Falls back to image-based extraction if text extraction fails.

    Args:
        pdf_path (str): Path to the PDF file

    Returns:
        Dict[str, Any]: JSON with list of dispositions and other extracted information
    """
    try:
        # First, try to extract text using PyPDF2
        will_text = extract_text_from_pdf(pdf_path)
        extraction_method = "text_extraction"

        # Check if text extraction failed or produced insufficient text
        if not will_text or "Error" in will_text or len(will_text.strip()) < 50:
            print(
                f"⚠️  Text extraction failed or insufficient text. Attempting image-based extraction..."
            )

            # Try image-based extraction
            will_text = extract_text_from_images(pdf_path)
            extraction_method = "image_extraction"

            if not will_text or "Error" in will_text:
                return {
                    "status": "error",
                    "error_message": "Failed to extract text from PDF using both text and image methods",
                    "dispositions": [],
                    "extraction_method": "failed",
                }

        print(f"✅ Text extracted using {extraction_method}")
        print(f"📄 Extracted text length: {len(will_text)} characters")

        # Prepare the system prompt for OpenAI
        system_prompt = """You are an expert in Philippine Succession Law and will analysis. 
        Your task is to analyze will documents and extract all dispositions (bequests, legacies, and devises) mentioned in the will.
        
        A disposition is any provision in a will that transfers property, assets, or benefits to beneficiaries.
        
        Return your response as a valid JSON object with the following structure:
        {
            "status": "success",
            "dispositions": [
                {
                    "type": "bequest|legacy|devise|gift",
                    "beneficiary": "name of beneficiary",
                    "property": "description of property/asset",
                    "value": "monetary value if specified or 'not specified'",
                    "conditions": "any conditions attached to the disposition or 'none'",
                    "clause_text": "exact text from the will containing this disposition"
                }
            ],
            "total_dispositions": number,
            "executor": "name of executor if mentioned",
            "witnesses": ["list of witness names if mentioned"],
            "analysis_notes": "any additional relevant observations"
        }"""

        # Prepare the user prompt
        user_prompt = f"""Please analyze the following will document and extract all dispositions. 
        Focus on identifying:
        1. All bequests, legacies, and devises
        2. The beneficiaries of each disposition
        3. The property or assets being transferred
        4. Any conditions or restrictions
        5. The executor and witnesses mentioned
        
        Will document text:
        {will_text}
        
        Please provide a complete JSON response with all dispositions found."""

        # Call OpenAI API
        response = get_openai_response(
            user_prompt=user_prompt,
            system_prompt=system_prompt,
            model="gpt-4o",  # Use latest model for better analysis
            output_format="json",
            temperature=0.3,  # Lower temperature for more consistent extraction
        )

        # Validate that response is a dictionary and add extraction method info
        if isinstance(response, dict):
            response["extraction_method"] = extraction_method
            response["text_length"] = len(will_text)
            return response
        else:
            return {
                "status": "error",
                "error_message": "Unexpected response format from OpenAI",
                "dispositions": [],
                "extraction_method": extraction_method,
            }

    except Exception as e:
        return {
            "status": "error",
            "error_message": f"Error processing will document: {str(e)}",
            "dispositions": [],
            "extraction_method": "failed",
        }
