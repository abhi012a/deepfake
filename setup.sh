#!/bin/bash

# Setup script for Deepfake Detection Application
# Runs on Linux/macOS

echo "╔════════════════════════════════════════════════════════════╗"
echo "║  Deepfake Detection Application - Setup Script             ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""

# Check Python version
echo "📌 Checking Python version..."
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
echo "✅ Python version: $PYTHON_VERSION"
echo ""

# Check FFmpeg
echo "📌 Checking FFmpeg..."
if ! command -v ffmpeg &> /dev/null; then
    echo "❌ FFmpeg is not installed. Installing..."
    if [[ "$OSTYPE" == "darwin"* ]]; then
        brew install ffmpeg
    elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
        sudo apt-get update
        sudo apt-get install -y ffmpeg
    fi
else
    FFMPEG_VERSION=$(ffmpeg -version 2>&1 | head -n 1)
    echo "✅ FFmpeg installed: $FFMPEG_VERSION"
fi
echo ""

# Create virtual environment
echo "📌 Creating Python virtual environment..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "✅ Virtual environment created"
else
    echo "ℹ️  Virtual environment already exists"
fi
echo ""

# Activate virtual environment
echo "📌 Activating virtual environment..."
source venv/bin/activate
echo "✅ Virtual environment activated"
echo ""

# Install dependencies
echo "📌 Installing Python dependencies..."
if [ -f "backend/requirements.txt" ]; then
    pip install -r backend/requirements.txt
    echo "✅ Dependencies installed"
else
    echo "❌ requirements.txt not found"
    exit 1
fi
echo ""

# Create necessary directories
echo "📌 Creating necessary directories..."
mkdir -p uploads uploads/temp
echo "✅ Directories created"
echo ""

# Display next steps
echo "╔════════════════════════════════════════════════════════════╗"
echo "║  Setup Complete!                                           ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""
echo "Next steps:"
echo ""
echo "1️⃣  Start the backend server:"
echo "   cd backend"
echo "   python main.py"
echo ""
echo "2️⃣  Open the frontend (in another terminal):"
echo "   cd frontend"
echo "   python -m http.server 8000"
echo ""
echo "3️⃣  Visit http://localhost:8000 in your browser"
echo ""
echo "📖 For more information, see README.md"
echo ""
