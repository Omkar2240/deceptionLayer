@echo off
title DeceptionLayer - AI-Powered Deception Detection

echo 🚀 Starting DeceptionLayer - AI-Powered Deception Detection
echo ============================================================

:: Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python is not installed. Please install Python 3.8+ and try again.
    pause
    exit /b 1
)

:: Check if Node.js is installed
node --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Node.js is not installed. Please install Node.js 16+ and try again.
    pause
    exit /b 1
)

:: Start backend in a new window
echo 🐍 Starting Python Backend Server...
start "DeceptionLayer Backend" cmd /k "cd backend && if not exist venv (echo 📦 Creating Python virtual environment... && python -m venv venv) && echo 🔧 Activating virtual environment... && call venv\Scripts\activate && echo 📥 Installing Python dependencies... && pip install -r requirements.txt && echo 🌐 Starting Flask server on http://localhost:5000 && python app.py"

:: Wait a moment for backend to initialize
timeout /t 5 /nobreak >nul

:: Start frontend in a new window
echo ⚛️  Starting Next.js Frontend Server...
start "DeceptionLayer Frontend" cmd /k "cd frontend && echo 📥 Installing Node.js dependencies... && npm install && echo 🌐 Starting Next.js server on http://localhost:3000 && npm run dev"

echo.
echo ✅ Both servers are starting up in separate windows!
echo 🔗 Frontend: http://localhost:3000
echo 🔗 Backend API: http://localhost:5000
echo 🔗 API Health Check: http://localhost:5000/health
echo.
echo Close the server windows to stop the application.
echo.
pause
