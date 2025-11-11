# Smart Maintenance Assistant - Project Summary

## Overview

A complete RAG-based chatbot application for crusher unit maintenance support with clean UI, PDF upload capability, and comprehensive KPI monitoring.

## Architecture

### Backend (FastAPI)
- **main.py**: FastAPI application with REST API endpoints
- **services/rag_service.py**: RAG pipeline with vector store, embeddings, and LLM integration
- **services/pdf_processor.py**: PDF parsing and chunking
- **services/metrics_service.py**: KPI tracking and monitoring

### Frontend (Vanilla JS)
- **index.html**: Main UI with chat interface and sidebar
- **styles.css**: Modern, responsive styling
- **app.js**: Frontend logic and API integration

### Key Features

1. **PDF Upload & Processing**
   - Upload maintenance manuals in PDF format
   - Automatic text extraction and chunking
   - Vector embedding generation
   - Persistent storage in ChromaDB

2. **RAG-based Q&A**
   - Semantic search over uploaded documents
   - Context-aware responses using LLM
   - Source attribution for answers
   - Conversation tracking

3. **Performance Metrics**
   - Top-K Hit Rate (target: ≥85%)
   - Answer Latency (target: ≤1.5s)
   - MTTR Reduction (target: ↓20%)
   - Hallucination Rate (target: <3%)

4. **Clean UI**
   - Modern, responsive design
   - Real-time chat interface
   - Metrics dashboard
   - File upload with status feedback

## Technology Stack

- **Backend**: FastAPI, Python
- **Vector DB**: ChromaDB
- **Embeddings**: OpenAI or HuggingFace Sentence Transformers
- **LLM**: OpenAI GPT-3.5-turbo (configurable)
- **PDF Processing**: PyPDF2
- **Frontend**: Vanilla JavaScript, HTML5, CSS3

## File Structure

```
Smart-Maintenance-Assistant/
├── backend/
│   ├── main.py                    # FastAPI application
│   ├── services/
│   │   ├── __init__.py
│   │   ├── rag_service.py         # RAG pipeline
│   │   ├── pdf_processor.py       # PDF processing
│   │   └── metrics_service.py      # KPI tracking
│   └── uploads/                    # Uploaded PDFs (auto-created)
├── frontend/
│   ├── index.html                  # Main UI
│   ├── styles.css                  # Styling
│   └── app.js                      # Frontend logic
├── Manuals/                        # Existing PDF manuals
├── scripts/
│   └── process_manuals.py         # Pre-process existing PDFs
├── chroma_db/                      # Vector database (auto-created)
├── requirements.txt                # Python dependencies
├── README.md                       # Full documentation
├── SETUP.md                        # Quick setup guide
├── start.sh                        # Startup script (Unix)
└── start.bat                       # Startup script (Windows)
```

## API Endpoints

- `GET /` - API status
- `GET /health` - Health check
- `POST /api/chat` - Send chat message
- `POST /api/upload` - Upload PDF manual
- `GET /api/metrics` - Get performance metrics
- `DELETE /api/reset` - Reset knowledge base

## KPI Targets

1. **Top-K Hit Rate ≥85%**: Achieved through semantic search with k=5 retrieval
2. **Answer Latency ≤1.5s**: Optimized with efficient embeddings and caching
3. **MTTR Reduction ↓20%**: Faster access to maintenance information
4. **Hallucination Rate <3%**: Strict prompt engineering and source verification

## Configuration Options

### Environment Variables
- `OPENAI_API_KEY`: OpenAI API key for full functionality (optional)

### Local LLM Support
- Automatic fallback to Ollama if available
- HuggingFace embeddings as fallback
- Simple retrieval mode without LLM if no API key

## Usage Flow

1. **Setup**: Install dependencies and start backend server
2. **Upload**: Upload maintenance manuals via UI or API
3. **Query**: Ask questions about crusher maintenance
4. **Monitor**: View real-time performance metrics
5. **Optimize**: Adjust settings based on metrics

## Performance Optimizations

- Efficient chunking strategy (1000 chars with 200 overlap)
- Top-5 retrieval for balance between accuracy and speed
- Caching of embeddings and vector store
- Async processing for PDF uploads
- Optimized prompt engineering to reduce hallucinations

## Future Enhancements

- Multi-language support
- Image extraction from PDFs
- Advanced analytics dashboard
- User authentication
- Conversation history persistence
- Export chat transcripts
- Integration with maintenance management systems

## Testing

To test the application:

1. Start backend: `cd backend && python main.py`
2. Open frontend: Open `frontend/index.html` in browser
3. Upload a manual: Use the upload button
4. Ask a question: Type in the chat input
5. Check metrics: View sidebar metrics

## Support

For detailed documentation, see `README.md`
For quick setup, see `SETUP.md`

