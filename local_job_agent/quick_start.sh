#!/bin/bash
# Quick start script for Local AI Job Auto-Apply Agent

echo "🚀 Local AI Job Auto-Apply Agent - Quick Start"
echo ""

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 not found. Please install Python 3.10+"
    exit 1
fi

# Check Ollama
if ! command -v ollama &> /dev/null; then
    echo "❌ Ollama not found. Please install Ollama from https://ollama.ai"
    exit 1
fi

echo "✓ Python found"
echo "✓ Ollama found"
echo ""

# Check if config exists
if [ ! -f "config.json" ]; then
    echo "📝 Creating config.json from example..."
    cp config.json.example config.json
    echo "⚠️  Please edit config.json with your details before running!"
    exit 0
fi

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

echo "🔧 Activating virtual environment..."
source venv/bin/activate

echo "📥 Installing dependencies..."
pip install -r requirements.txt

echo "🌐 Installing Playwright browsers..."
playwright install chromium

echo ""
echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "1. Edit config.json with your details"
echo "2. Place your resume PDF in the project directory"
echo "3. Make sure Ollama is running: ollama serve"
echo "4. Pull required models:"
echo "   ollama pull phi-3-mini"
echo "   ollama pull llama3.2:3b"
echo "   ollama pull llama3.1:8b"
echo "5. Run: python main.py"
echo ""

