import os
import PyPDF2
import json
from datetime import datetime
from typing import Dict, List, Tuple

class DocumentProcessor:
    """Process and extract text from uploaded documents"""
    
    SUPPORTED_FORMATS = ['.pdf', '.txt', '.docx']
    MAX_FILE_SIZE = 25 * 1024 * 1024  # 25MB
    UPLOAD_DIR = "uploads"
    
    def __init__(self):
        """Initialize document processor"""
        if not os.path.exists(self.UPLOAD_DIR):
            os.makedirs(self.UPLOAD_DIR)
    
    def validate_file(self, filename: str, file_size: int) -> Tuple[bool, str]:
        """Validate uploaded file"""
        # Check size
        if file_size > self.MAX_FILE_SIZE:
            return False, f"File too large (max {self.MAX_FILE_SIZE / 1024 / 1024}MB)"
        
        # Check extension
        ext = os.path.splitext(filename)[1].lower()
        if ext not in self.SUPPORTED_FORMATS:
            return False, f"Unsupported format. Supported: {', '.join(self.SUPPORTED_FORMATS)}"
        
        return True, "Valid"
    
    def save_file(self, uploaded_file) -> Tuple[bool, str]:
        """Save uploaded file"""
        try:
            filename = uploaded_file.name
            filepath = os.path.join(self.UPLOAD_DIR, filename)
            
            with open(filepath, 'wb') as f:
                f.write(uploaded_file.getbuffer())
            
            return True, filepath
        except Exception as e:
            return False, str(e)
    
    def extract_text_from_pdf(self, filepath: str) -> str:
        """Extract text from PDF"""
        try:
            text = ""
            with open(filepath, 'rb') as f:
                pdf_reader = PyPDF2.PdfReader(f)
                for page_num in range(len(pdf_reader.pages)):
                    page = pdf_reader.pages[page_num]
                    text += page.extract_text() + "\n"
            return text.strip()
        except Exception as e:
            return f"Error reading PDF: {str(e)}"
    
    def extract_text_from_txt(self, filepath: str) -> str:
        """Extract text from TXT"""
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                return f.read().strip()
        except Exception as e:
            return f"Error reading TXT: {str(e)}"
    
    def extract_text_from_docx(self, filepath: str) -> str:
        """Extract text from DOCX"""
        try:
            from docx import Document
            doc = Document(filepath)
            text = ""
            for para in doc.paragraphs:
                text += para.text + "\n"
            return text.strip()
        except ImportError:
            return "Note: DOCX support requires 'python-docx' package"
        except Exception as e:
            return f"Error reading DOCX: {str(e)}"
    
    def extract_text(self, filepath: str) -> str:
        """Extract text from any supported file"""
        ext = os.path.splitext(filepath)[1].lower()
        
        if ext == '.pdf':
            return self.extract_text_from_pdf(filepath)
        elif ext == '.txt':
            return self.extract_text_from_txt(filepath)
        elif ext == '.docx':
            return self.extract_text_from_docx(filepath)
        else:
            return "Unsupported file format"
    
    def get_file_info(self, filepath: str) -> Dict:
        """Get file information"""
        try:
            stat = os.stat(filepath)
            return {
                'filename': os.path.basename(filepath),
                'size': stat.st_size,
                'size_mb': round(stat.st_size / (1024 * 1024), 2),
                'uploaded_at': datetime.fromtimestamp(stat.st_ctime),
                'path': filepath
            }
        except Exception as e:
            return {'error': str(e)}
    
    def cleanup_file(self, filepath: str) -> bool:
        """Delete a file"""
        try:
            if os.path.exists(filepath):
                os.remove(filepath)
            return True
        except Exception as e:
            return False
