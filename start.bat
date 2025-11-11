@echo off
REM Smart Maintenance Assistant - Startup Script (Windows)

echo 🔧 Starting Smart Maintenance Assistant...

REM Check if virtual environment exists
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
)

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Install dependencies
echo Installing dependencies...
pip install -r requirements.txt

REM Check for .env file
if not exist ".env" (
    echo ⚠️  Warning: .env file not found. Creating from .env.example...
    if exist ".env.example" (
        copy .env.example .env
        echo Please edit .env file and add your OPENAI_API_KEY (optional)
    )
)

REM Create necessary directories
if not exist "backend\uploads" mkdir backend\uploads
if not exist "chroma_db" mkdir chroma_db

REM Start backend server
echo Starting backend server...
cd backend
start python main.py

REM Wait a moment
timeout /t 2 /nobreak >nul

echo.
echo ✅ Backend server started at http://localhost:8000
echo 📊 API docs available at http://localhost:8000/docs
echo.
echo To start the frontend:
echo   cd frontend
echo   python -m http.server 3000
echo.
echo Then open http://localhost:3000 in your browser
echo.
pause

