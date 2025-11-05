"""
PDF Processor for extracting text from health scheme documents
"""

import PyPDF2
from pathlib import Path
from typing import Optional
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class PDFProcessor:
    """Process PDF documents and extract text"""
    
    def __init__(self, pdf_path: Path):
        self.pdf_path = Path(pdf_path)
        self.text_content = ""
        self.chunks = []
        
    def load_pdf(self) -> bool:
        """Load and extract text from PDF"""
        try:
            if not self.pdf_path.exists():
                logger.error(f"PDF file not found: {self.pdf_path}")
                return False
            
            with open(self.pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                num_pages = len(pdf_reader.pages)
                
                logger.info(f"Processing {num_pages} pages from {self.pdf_path}")
                
                # Extract text from all pages
                text_parts = []
                for page_num in range(num_pages):
                    try:
                        page = pdf_reader.pages[page_num]
                        text = page.extract_text()
                        if text.strip():
                            text_parts.append(text)
                            logger.info(f"Extracted text from page {page_num + 1}")
                    except Exception as e:
                        logger.warning(f"Error extracting text from page {page_num + 1}: {str(e)}")
                        continue
                
                self.text_content = "\n\n".join(text_parts)
                
                # Chunk text for better processing
                self._chunk_text()
                
                logger.info(f"Successfully extracted {len(self.text_content)} characters from PDF")
                return True
                
        except Exception as e:
            logger.error(f"Error loading PDF: {str(e)}")
            return False
    
    def _chunk_text(self, chunk_size: int = 1000, overlap: int = 200):
        """Split text into chunks for better processing"""
        if not self.text_content:
            return
        
        # Simple chunking by character count
        text = self.text_content
        chunks = []
        
        start = 0
        while start < len(text):
            end = start + chunk_size
            chunk = text[start:end]
            
            # Try to break at sentence or paragraph boundary
            if end < len(text):
                # Look for sentence endings
                for delimiter in ['. ', '.\n', '!\n', '?\n', '\n\n']:
                    last_delim = chunk.rfind(delimiter)
                    if last_delim > chunk_size * 0.5:  # Only break if we're past halfway
                        chunk = chunk[:last_delim + len(delimiter)]
                        end = start + len(chunk)
                        break
            
            chunks.append(chunk.strip())
            start = end - overlap  # Overlap for context
        
        self.chunks = chunks
        logger.info(f"Created {len(chunks)} text chunks")
    
    def get_text(self, max_length: Optional[int] = None) -> str:
        """Get extracted text content"""
        if max_length:
            return self.text_content[:max_length]
        return self.text_content
    
    def get_chunks(self) -> list:
        """Get text chunks"""
        return self.chunks
    
    def search_text(self, query: str, max_results: int = 5) -> list:
        """Search for query in text chunks"""
        query_lower = query.lower()
        results = []
        
        for i, chunk in enumerate(self.chunks):
            if query_lower in chunk.lower():
                results.append({
                    'chunk_index': i,
                    'text': chunk,
                    'relevance': chunk.lower().count(query_lower)
                })
        
        # Sort by relevance
        results.sort(key=lambda x: x['relevance'], reverse=True)
        return results[:max_results]

