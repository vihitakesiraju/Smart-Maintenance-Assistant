#!/bin/bash

# Smart Maintenance Assistant - Startup Script

echo "🔧 Starting Smart Maintenance Assistant..."

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt

# Check for .env file
if [ ! -f ".env" ]; then
    echo "⚠️  Warning: .env file not found. Creating from .env.example..."
    if [ -f ".env.example" ]; then
        cp .env.example .env
        echo "Please edit .env file and add your OPENAI_API_KEY (optional)"
    fi
fi

# Create necessary directories
mkdir -p backend/uploads
mkdir -p chroma_db

# Start backend server
echo "Starting backend server..."
cd backend
python main.py &

# Wait a moment for server to start
sleep 2

echo ""
echo "✅ Backend server started at http://localhost:8000"
echo "📊 API docs available at http://localhost:8000/docs"
echo ""
echo "To start the frontend:"
echo "  cd frontend"
echo "  python -m http.server 3000"
echo ""
echo "Then open http://localhost:3000 in your browser"
echo ""
echo "Press Ctrl+C to stop the server"

