"""
PDF Processing Service
Handles PDF upload, parsing, and chunking
"""
import os
import aiofiles
from typing import List, Dict, Tuple, Optional
from pathlib import Path
import PyPDF2
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document
import re

class PDFProcessor:
    def __init__(self):
        self.upload_dir = Path("uploads")
        self.upload_dir.mkdir(exist_ok=True)
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1200,
            chunk_overlap=200,
            length_function=len,
            separators=["\n\n", "\n", ". ", " ", ""],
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
        # Extract index topics first (if available)
        index_topics = self._extract_index_topics(pdf_path)
        
        # Extract text
        page_texts, page_metadatas = self._extract_pages_with_metadata(pdf_path, index_topics)
        
        if not page_texts:
            raise Exception("No text extracted from PDF")
        
        # Split into chunks while preserving metadata
        chunks = self.text_splitter.create_documents(page_texts, metadatas=page_metadatas)
        
        # Enrich chunk metadata
        pdf_name = Path(pdf_path).name
        for i, chunk in enumerate(chunks):
            chunk.metadata.setdefault("source", pdf_name)
            chunk.metadata["chunk_index"] = i
            chunk.metadata["file_path"] = pdf_path
        
        return chunks

    def _extract_pages_with_metadata(self, pdf_path: str, index_topics: Optional[Dict[int, str]] = None) -> Tuple[List[str], List[Dict]]:
        texts: List[str] = []
        metadatas: List[Dict] = []
        pdf_name = Path(pdf_path).name

        try:
            with open(pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)

                for page_num, page in enumerate(pdf_reader.pages, start=1):
                    raw_text = page.extract_text() or ""
                    cleaned_text = raw_text.strip()
                    if not cleaned_text:
                        continue

                    section_title = self._extract_section_title(cleaned_text, page_num)
                    topic = self._infer_topic(cleaned_text, section_title, page_num, index_topics)

                    texts.append(cleaned_text)
                    metadatas.append(
                        {
                            "source": pdf_name,
                            "page_num": page_num,
                            "section_title": section_title,
                            "topic": topic,
                        }
                    )
        except Exception as e:
            raise Exception(f"Error extracting text from PDF: {str(e)}")

        return texts, metadatas

    def _extract_section_title(self, text: str, page_num: int) -> str:
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        for line in lines:
            cleaned_line = re.sub(r"\s+", " ", line)
            if 4 <= len(cleaned_line) <= 140:
                return cleaned_line
        return f"Page {page_num}"

    def _infer_topic(self, text: str, section_title: str, page_num: int, index_topics: Optional[Dict[int, str]] = None) -> str:
        # First, try to match from index topics based on page number
        if index_topics:
            # Check exact page match
            if page_num in index_topics:
                return index_topics[page_num]
            # Check if page falls within a range (within 2 pages of a topic's page)
            for topic_page, topic_name in index_topics.items():
                if abs(page_num - topic_page) <= 2:
                    return topic_name
        
        # Fallback to keyword matching
        keywords = [
            "maintenance",
            "operation",
            "safety",
            "inspection",
            "lubrication",
            "troubleshooting",
            "specification",
            "installation",
            "overview",
            "warning",
            "procedure",
            "repair",
        ]

        lowered_text = text.lower()
        matched_topics = [word for word in keywords if word in lowered_text]

        if matched_topics:
            return ", ".join(dict.fromkeys(matched_topics))  # preserve order, remove duplicates

        fallback = section_title.lower()
        fallback = re.sub(r"[^a-z0-9\s\-]", "", fallback)
        fallback = re.sub(r"\s+", " ", fallback).strip()
        return fallback or "general"
    
    def _extract_index_topics(self, pdf_path: str) -> Dict[int, str]:
        """
        Extract topic headings from the index/table of contents page.
        Returns a dictionary mapping page numbers to topic names.
        """
        index_topics: Dict[int, str] = {}
        
        try:
            with open(pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                total_pages = len(pdf_reader.pages)
                
                # Check first 10 pages for index/TOC (usually in first few pages)
                search_range = min(10, total_pages)
                
                for page_num in range(1, search_range + 1):
                    page = pdf_reader.pages[page_num - 1]
                    page_text = page.extract_text() or ""
                    
                    if self._is_index_page(page_text):
                        topics = self._parse_topics_from_index(page_text)
                        index_topics.update(topics)
                        break  # Found index page, no need to continue
        except Exception as e:
            print(f"Warning: Could not extract index topics: {e}")
        
        return index_topics
    
    def _is_index_page(self, text: str) -> bool:
        """Check if a page is likely an index/table of contents page"""
        text_lower = text.lower()
        index_indicators = [
            "table of contents",
            "contents",
            "index",
            "table of content",
            "toc",
        ]
        
        # Check for index indicators
        has_indicator = any(indicator in text_lower for indicator in index_indicators)
        
        # Check for common TOC patterns: topic names followed by page numbers
        # Pattern: text followed by numbers (e.g., "Introduction .......... 5")
        has_toc_pattern = bool(re.search(r'\.{2,}\s*\d+', text) or re.search(r'\w+\s+\d+$', text, re.MULTILINE))
        
        # Should have multiple lines that look like TOC entries
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        has_multiple_entries = len([line for line in lines if re.search(r'\d+$', line.strip())]) >= 3
        
        return has_indicator and (has_toc_pattern or has_multiple_entries)
    
    def _parse_topics_from_index(self, index_text: str) -> Dict[int, str]:
        """
        Parse topic headings and their page numbers from index text.
        Returns dictionary mapping page numbers to topic names.
        """
        topics: Dict[int, str] = {}
        lines = [line.strip() for line in index_text.splitlines() if line.strip()]
        
        for line in lines:
            # Skip header lines
            line_lower = line.lower()
            if any(skip in line_lower for skip in ["table of contents", "contents", "page", "index"]):
                continue
            
            # Pattern 1: "Topic Name .......... 5" or "Topic Name ... 5"
            match1 = re.search(r'^(.+?)\s*\.{2,}\s*(\d+)$', line)
            if match1:
                topic_name = match1.group(1).strip()
                page_num = int(match1.group(2))
                if topic_name and 1 <= page_num <= 1000:  # Reasonable page range
                    topics[page_num] = self._clean_topic_name(topic_name)
                continue
            
            # Pattern 2: "Topic Name 5" (topic followed by page number)
            match2 = re.search(r'^(.+?)\s+(\d+)$', line)
            if match2:
                topic_name = match2.group(1).strip()
                page_num = int(match2.group(2))
                # Only accept if topic name is reasonable length and page number is valid
                if 3 <= len(topic_name) <= 100 and 1 <= page_num <= 1000:
                    topics[page_num] = self._clean_topic_name(topic_name)
                continue
            
            # Pattern 3: Numbered list format "1. Topic Name 5" or "1 Topic Name 5"
            match3 = re.search(r'^\d+[\.\)]?\s*(.+?)\s+(\d+)$', line)
            if match3:
                topic_name = match3.group(1).strip()
                page_num = int(match3.group(2))
                if 3 <= len(topic_name) <= 100 and 1 <= page_num <= 1000:
                    topics[page_num] = self._clean_topic_name(topic_name)
        
        return topics
    
    def _clean_topic_name(self, topic: str) -> str:
        """Clean and normalize topic name"""
        # Remove extra whitespace
        topic = re.sub(r'\s+', ' ', topic).strip()
        # Remove leading/trailing punctuation
        topic = re.sub(r'^[^\w]+|[^\w]+$', '', topic)
        # Capitalize first letter of each word (title case)
        words = topic.split()
        if words:
            topic = ' '.join(word.capitalize() if word else '' for word in words)
        return topic or "General"

