"""
PDF Processing Service
Handles PDF upload, parsing, and chunking
"""
import os
import aiofiles
from typing import List, Dict
from pathlib import Path
import PyPDF2
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document

class PDFProcessor:
    def __init__(self):
        self.upload_dir = Path("uploads")
        self.upload_dir.mkdir(exist_ok=True)
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            length_function=len,
        )
    
    async def save_uploaded_file(self, file) -> str:
        """Save uploaded PDF file"""
        file_path = self.upload_dir / file.filename
        async with aiofiles.open(file_path, 'wb') as f:
            content = await file.read()
            await f.write(content)
        return str(file_path)
    
    def extract_text_from_pdf(self, pdf_path: str) -> str:
        """Extract text from PDF file"""
        text = ""
        try:
            with open(pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
        except Exception as e:
            raise Exception(f"Error extracting text from PDF: {str(e)}")
        return text
    
    async def process_pdf(self, pdf_path: str) -> List[Document]:
        """
        Process PDF: extract text and split into chunks
        Returns list of Document objects for vector store
        """
        # Extract text
        text = self.extract_text_from_pdf(pdf_path)
        
        if not text.strip():
            raise Exception("No text extracted from PDF")
        
        # Split into chunks
        chunks = self.text_splitter.create_documents([text])
        
        # Add metadata
        pdf_name = Path(pdf_path).name
        for i, chunk in enumerate(chunks):
            chunk.metadata = {
                "source": pdf_name,
                "chunk_index": i,
                "file_path": pdf_path
            }
        
        return chunks

