# Quick Setup Guide

## Prerequisites

- Python 3.8 or higher
- pip package manager
- (Optional) OpenAI API key for full functionality

## Installation Steps

### 1. Navigate to Project Directory

```bash
cd "Smart-Maintenance-Assistant"
```

### 2. Create Virtual Environment

**On macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

**On Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Set Up Environment Variables (Optional)

Create a `.env` file in the project root:

```bash
OPENAI_API_KEY=your-api-key-here
```

Or export it:
```bash
export OPENAI_API_KEY="your-api-key-here"
```

**Note:** The application will work without an API key using local embeddings, but responses will be limited.

### 5. Create Required Directories

```bash
mkdir -p backend/uploads
mkdir -p chroma_db
```

### 6. Process Existing Manuals (Optional)

To pre-process the PDFs in the `Manuals/` directory:

```bash
python scripts/process_manuals.py
```

### 7. Start the Backend Server

```bash
cd backend
python main.py
```

The API will be available at `http://localhost:8000`

### 8. Start the Frontend

Open a new terminal:

```bash
cd frontend
python -m http.server 3000
```

Or simply open `frontend/index.html` in your web browser.

### 9. Access the Application

Open your browser and navigate to:
- Frontend: `http://localhost:3000` (if using HTTP server)
- API Docs: `http://localhost:8000/docs`

## Using the Application

1. **Upload Manuals**: Click "Choose PDF File" in the sidebar to upload maintenance manuals
2. **Ask Questions**: Type your question in the chat input and press Enter
3. **View Metrics**: Check the sidebar for real-time performance metrics

## Troubleshooting

### Issue: Module not found errors

**Solution:** Make sure you're in the virtual environment and all dependencies are installed:
```bash
pip install -r requirements.txt
```

### Issue: Port already in use

**Solution:** Change the port in `backend/main.py`:
```python
uvicorn.run(app, host="0.0.0.0", port=8001)  # Use different port
```

### Issue: PDF upload fails

**Solution:** 
- Ensure PDFs are not password-protected
- Check that PDFs contain extractable text (not just images)
- Verify file size is reasonable (< 50MB recommended)

### Issue: Slow responses

**Solution:**
- Use OpenAI API key for faster responses
- Reduce chunk size in `backend/services/pdf_processor.py`
- Use GPU for embeddings (if available)

## Next Steps

- Upload your maintenance manuals
- Ask questions about crusher maintenance
- Monitor performance metrics
- Customize prompts and settings as needed

## Support

For issues or questions, refer to the main README.md file.

