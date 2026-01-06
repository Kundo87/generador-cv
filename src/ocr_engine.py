import pytesseract
from pdf2image import convert_from_path
import os
from typing import List

class OCREngine:
    def __init__(self, tesseract_cmd: str = None):
        if tesseract_cmd:
            pytesseract.pytesseract.tesseract_cmd = tesseract_cmd
            
    def extract_text_from_image(self, image_path: str) -> str:
        try:
            return pytesseract.image_to_string(image_path)
        except Exception as e:
            return f"Error OCR: {str(e)}"

    def extract_text_from_pdf(self, pdf_path: str) -> str:
        text = ""
        try:
            # Convert PDF to images
            images = convert_from_path(pdf_path)
            for i, image in enumerate(images):
                text += pytesseract.image_to_string(image) + "\n"
            return text
        except Exception as e:
            # Fallback to simple PDF extraction if OCR fails or poppler missing
            try:
                # Basic text extraction fallback could go here
                return f"Error OCR (necesita Poppler): {str(e)}"
            except:
                return f"Error Fatal OCR: {str(e)}"
