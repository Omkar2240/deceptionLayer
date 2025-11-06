#!/bin/bash

# DeceptionLayer Startup Script
# This script starts both the backend Flask server and frontend Next.js server

echo "🚀 Starting DeceptionLayer - AI-Powered Deception Detection"
echo "============================================================"

# Check if Python is installed
if ! command -v python &> /dev/null; then
    echo "❌ Python is not installed. Please install Python 3.8+ and try again."
    exit 1
fi

# Check if Node.js is installed
if ! command -v node &> /dev/null; then
    echo "❌ Node.js is not installed. Please install Node.js 16+ and try again."
    exit 1
fi

# Function to start backend
start_backend() {
    echo "🐍 Starting Python Backend Server..."
    cd backend
    
    # Check if virtual environment exists
    if [ ! -d "venv" ]; then
        echo "📦 Creating Python virtual environment..."
        python -m venv venv
    fi
    
    # Activate virtual environment
    if [[ "$OSTYPE" == "msys" || "$OSTYPE" == "cygwin" ]]; then
        source venv/Scripts/activate
    else
        source venv/bin/activate
    fi
    
    # Install requirements
    echo "📥 Installing Python dependencies..."
    pip install -r requirements.txt
    
    # Start Flask server
    echo "🌐 Starting Flask server on http://localhost:5000"
    python app.py &
    BACKEND_PID=$!
    cd ..
}

# Function to start frontend
start_frontend() {
    echo "⚛️  Starting Next.js Frontend Server..."
    cd frontend
    
    # Install Node.js dependencies
    echo "📥 Installing Node.js dependencies..."
    npm install
    
    # Start Next.js development server
    echo "🌐 Starting Next.js server on http://localhost:3000"
    npm run dev &
    FRONTEND_PID=$!
    cd ..
}

# Function to cleanup on exit
cleanup() {
    echo ""
    echo "🛑 Shutting down servers..."
    if [ ! -z "$BACKEND_PID" ]; then
        kill $BACKEND_PID 2>/dev/null
    fi
    if [ ! -z "$FRONTEND_PID" ]; then
        kill $FRONTEND_PID 2>/dev/null
    fi
    echo "✅ Cleanup complete"
    exit 0
}

# Set up trap for cleanup on script exit
trap cleanup SIGINT SIGTERM

# Start services
start_backend
sleep 3  # Give backend time to start
start_frontend

echo ""
echo "✅ Both servers are starting up!"
echo "🔗 Frontend: http://localhost:3000"
echo "🔗 Backend API: http://localhost:5000"
echo "🔗 API Health Check: http://localhost:5000/health"
echo ""
echo "Press Ctrl+C to stop both servers"

# Wait for user to stop the script
wait
