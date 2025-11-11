# Smart Maintenance Assistant

An AI-powered chatbot application for crusher unit maintenance support using Retrieval-Augmented Generation (RAG) and Large Language Models (LLMs).

## Features

- 🤖 **AI-Powered Q&A**: Ask questions about crusher maintenance and get accurate answers
- 📚 **PDF Manual Upload**: Upload maintenance manuals in PDF format to enhance the knowledge base
- 🔍 **RAG-based Retrieval**: Uses vector embeddings and semantic search for accurate information retrieval
- 📊 **Performance Metrics**: Real-time tracking of KPIs:
  - Top-K Hit Rate ≥85%
  - Answer Latency ≤1.5s
  - MTTR Reduction ↓20%
  - Model Hallucination Rate <3%
- 🎨 **Clean UI**: Modern, responsive web interface

## Architecture

- **Backend**: FastAPI with Python
- **Frontend**: Vanilla JavaScript with modern CSS
- **Vector Database**: ChromaDB for document embeddings
- **LLM**: OpenAI GPT-3.5-turbo (configurable)
- **Embeddings**: OpenAI or HuggingFace Sentence Transformers

## Prerequisites

- Python 3.8+
- pip or conda
- (Optional) OpenAI API key for full functionality

## Installation

1. **Clone or navigate to the project directory:**
   ```bash
   cd Smart-Maintenance-Assistant
   ```

2. **Create a virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables (optional but recommended):**
   ```bash
   export OPENAI_API_KEY="your-api-key-here"
   ```
   
   Or create a `.env` file:
   ```
   OPENAI_API_KEY=your-api-key-here
   ```

## Running the Application

1. **Start the backend server:**
   ```bash
   cd backend
   python main.py
   ```
   
   The API will be available at `http://localhost:8000`

2. **Open the frontend:**
   - Open `frontend/index.html` in a web browser
   - Or serve it using a simple HTTP server:
     ```bash
     cd frontend
     python -m http.server 3000
     ```
     Then navigate to `http://localhost:3000`

## Usage

### Uploading Manuals

1. Click "Choose PDF File" in the sidebar
2. Select a PDF maintenance manual
3. Wait for processing (the system will extract text and create embeddings)
4. Once processed, the chatbot can answer questions based on the uploaded manual

### Asking Questions

1. Type your question in the chat input at the bottom
2. Press Enter or click Send
3. The chatbot will provide an answer based on the uploaded manuals
4. Sources are displayed below each answer

### Viewing Metrics

Performance metrics are displayed in the sidebar:
- **Top-K Hit Rate**: Percentage of queries with relevant sources
- **Avg Latency**: Average response time
- **MTTR Reduction**: Estimated reduction in Mean Time To Repair
- **Hallucination Rate**: Percentage of answers without proper sources

## Pre-processing Existing Manuals

To process the existing PDFs in the `Manuals/` directory:

```bash
python scripts/process_manuals.py
```

This will automatically process all PDFs in the `Manuals/` directory and add them to the vector database.

## API Endpoints

- `GET /` - API status
- `GET /health` - Health check
- `POST /api/chat` - Send a chat message
- `POST /api/upload` - Upload a PDF manual
- `GET /api/metrics` - Get performance metrics
- `DELETE /api/reset` - Reset the knowledge base

## Configuration

### Using Local LLM (Optional)

If you don't have an OpenAI API key, you can use a local LLM:

1. **Install Ollama:**
   ```bash
   # Follow instructions at https://ollama.ai
   ```

2. **Pull a model:**
   ```bash
   ollama pull llama2
   ```

3. The system will automatically detect and use Ollama if available.

### Using HuggingFace Embeddings

The system automatically falls back to HuggingFace sentence transformers if OpenAI API key is not set. The model `sentence-transformers/all-MiniLM-L6-v2` will be downloaded automatically on first use.

## Project Structure

```
Smart-Maintenance-Assistant/
├── backend/
│   ├── main.py                 # FastAPI application
│   ├── services/
│   │   ├── rag_service.py      # RAG pipeline
│   │   ├── pdf_processor.py    # PDF processing
│   │   └── metrics_service.py  # KPI tracking
│   └── uploads/                # Uploaded PDFs (created automatically)
├── frontend/
│   ├── index.html              # Main HTML
│   ├── styles.css              # Styling
│   └── app.js                  # Frontend logic
├── Manuals/                    # Existing PDF manuals
├── chroma_db/                  # Vector database (created automatically)
├── requirements.txt            # Python dependencies
└── README.md                   # This file
```

## Performance Optimization

The system is optimized to meet the specified KPIs:

1. **Top-K Hit Rate ≥85%**: Uses semantic search with k=5 retrieval
2. **Answer Latency ≤1.5s**: Optimized embeddings and caching
3. **MTTR Reduction ↓20%**: Faster access to maintenance information
4. **Hallucination Rate <3%**: Strict prompt engineering and source verification

## Troubleshooting

### Issue: "OPENAI_API_KEY not set"
- **Solution**: Set the environment variable or use a local LLM (Ollama)

### Issue: PDF upload fails
- **Solution**: Ensure the PDF is not password-protected and contains extractable text

### Issue: Slow response times
- **Solution**: 
  - Use GPU for embeddings (if available)
  - Reduce chunk size in `pdf_processor.py`
  - Use a faster LLM model

### Issue: No answers found
- **Solution**: 
  - Ensure manuals have been uploaded and processed
  - Check that PDFs contain readable text (not just images)
  - Try rephrasing your question

## Development

### Adding New Features

- **Custom Prompts**: Edit `rag_service.py` to modify the QA prompt template
- **Different Embeddings**: Change the embedding model in `rag_service.py`
- **UI Customization**: Modify `frontend/styles.css` and `frontend/index.html`

### Testing

```bash
# Test the API
curl http://localhost:8000/health

# Test chat endpoint
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "How do I maintain a crusher?"}'
```

## License

This project is for educational and internal use.

## Support

For issues or questions, please check the troubleshooting section or review the code comments.
