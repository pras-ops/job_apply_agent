@echo off
REM Quick start script for Local AI Job Auto-Apply Agent (Windows)

echo 🚀 Local AI Job Auto-Apply Agent - Quick Start
echo.

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python not found. Please install Python 3.10+
    exit /b 1
)

REM Check Ollama
ollama --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Ollama not found. Please install Ollama from https://ollama.ai
    exit /b 1
)

echo ✓ Python found
echo ✓ Ollama found
echo.

REM Check if config exists
if not exist "config.json" (
    echo 📝 Creating config.json from example...
    copy config.json.example config.json
    echo ⚠️  Please edit config.json with your details before running!
    exit /b 0
)

REM Check if virtual environment exists
if not exist "venv" (
    echo 📦 Creating virtual environment...
    python -m venv venv
)

echo 🔧 Activating virtual environment...
call venv\Scripts\activate.bat

echo 📥 Installing dependencies...
pip install -r requirements.txt

echo 🌐 Installing Playwright browsers...
playwright install chromium

echo.
echo ✅ Setup complete!
echo.
echo Next steps:
echo 1. Edit config.json with your details
echo 2. Place your resume PDF in the project directory
echo 3. Make sure Ollama is running: ollama serve
echo 4. Pull required models:
echo    ollama pull phi-3-mini
echo    ollama pull llama3.2:3b
echo    ollama pull llama3.1:8b
echo 5. Run: python main.py
echo.

