"""
Smart Maintenance Assistant - Main FastAPI Application
"""
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import List, Optional
import uvicorn
import time
from datetime import datetime
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

from services.rag_service import RAGService
from services.pdf_processor import PDFProcessor
from services.metrics_service import MetricsService

app = FastAPI(title="Smart Maintenance Assistant API")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
rag_service = RAGService()
pdf_processor = PDFProcessor()
metrics_service = MetricsService()

# Request/Response models
class ChatMessage(BaseModel):
    message: str
    conversation_id: Optional[str] = None

class ChatResponse(BaseModel):
    answer: str
    sources: List[str]
    latency: float
    conversation_id: str
    timestamp: str

class MetricsResponse(BaseModel):
    top_k_hit_rate: float
    avg_latency: float
    mttr_reduction: float
    hallucination_rate: float
    total_queries: int

@app.on_event("startup")
async def startup_event():
    """Initialize services on startup"""
    await rag_service.initialize()
    print("Smart Maintenance Assistant initialized successfully!")

@app.get("/")
async def root():
    return {"message": "Smart Maintenance Assistant API", "status": "running"}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

@app.post("/api/chat", response_model=ChatResponse)
async def chat(message: ChatMessage):
    """
    Main chat endpoint with RAG-based question answering
    """
    start_time = time.time()
    
    try:
        # Process query through RAG pipeline
        result = await rag_service.query(
            question=message.message,
            conversation_id=message.conversation_id
        )
        
        latency = time.time() - start_time
        
        # Record metrics
        metrics_service.record_query(
            query=message.message,
            latency=latency,
            has_answer=bool(result.get("answer")),
            sources_count=len(result.get("sources", []))
        )
        
        return ChatResponse(
            answer=result["answer"],
            sources=result["sources"],
            latency=round(latency, 3),
            conversation_id=result["conversation_id"],
            timestamp=datetime.now().isoformat()
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing query: {str(e)}")

@app.post("/api/upload")
async def upload_manual(file: UploadFile = File(...)):
    """
    Upload and process PDF manual
    """
    if not file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")
    
    try:
        # Save uploaded file
        file_path = await pdf_processor.save_uploaded_file(file)
        
        # Process PDF and add to vector store
        chunks = await pdf_processor.process_pdf(file_path)
        await rag_service.add_documents(chunks, file.filename)
        
        return {
            "message": "Manual uploaded and processed successfully",
            "filename": file.filename,
            "chunks": len(chunks),
            "timestamp": datetime.now().isoformat()
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing PDF: {str(e)}")

@app.get("/api/metrics", response_model=MetricsResponse)
async def get_metrics():
    """
    Get KPI metrics
    """
    metrics = metrics_service.get_metrics()
    return MetricsResponse(**metrics)

@app.get("/api/files")
async def list_files():
    """
    List all uploaded files in the knowledge base
    """
    try:
        files = await rag_service.list_uploaded_files()
        return {"files": files, "count": len(files)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error listing files: {str(e)}")

@app.delete("/api/files/{filename}")
async def delete_file(filename: str):
    """
    Delete a specific file from the knowledge base
    """
    try:
        # URL decode the filename
        import urllib.parse
        decoded_filename = urllib.parse.unquote(filename)
        
        success = await rag_service.delete_file(decoded_filename)
        if success:
            return {"message": f"File '{decoded_filename}' deleted successfully"}
        else:
            raise HTTPException(status_code=404, detail=f"File '{decoded_filename}' not found")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error deleting file: {str(e)}")

@app.delete("/api/reset")
async def reset_knowledge_base():
    """
    Reset the knowledge base (for testing/development)
    """
    await rag_service.reset()
    metrics_service.reset()
    return {"message": "Knowledge base reset successfully"}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)

