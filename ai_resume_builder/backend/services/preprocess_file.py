import os
from pydoc import text
import pdfplumber
import docx

def extract_text_from_file(file_path: str) -> str:
    """Detects file type and extracts text from a PDF or DOCX file."""
    _,ext = os.path.splitext(file_path)
    ext = ext.lower()
    
    if ext == '.pdf':
        return _read_pdf(file_path)
    elif ext == '.docx':
        return _read_docx(file_path)
    elif ext == '.txt' or ext == '.md':
        return _read_text(file_path)
    else:
        raise ValueError(f"Unsupported file type: {ext}")
    
def _read_pdf(path: str) -> str:
    text = ""
    try:
        with pdfplumber.open(path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
    except Exception as e:
        raise Exception(f"Error reading PDF: {e}")
    return text.strip()
    
def _read_docx(path: str) -> str:
    try:
        doc = docx.Document(path)
        return "\n".join([para.text for para in doc.paragraphs])
    except Exception as e:
        raise Exception(f"Error reading DOCX: {e}")
    
def _read_text(path: str) -> str:
    try:
        with open(path, 'r', encoding='utf-8') as f:
            return f.read()
    except Exception as e:
        raise Exception(f"Error reading text file: {e}")