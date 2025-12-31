# Installation Guide

## Prerequisites

1. **Python 3.10 or higher**
   - Download from [python.org](https://www.python.org/downloads/)
   - Make sure to add Python to PATH during installation

2. **Ollama**
   - Download from [ollama.ai](https://ollama.ai)
   - Install and start Ollama service
   - Verify it's running: `ollama --version`

3. **Required Ollama Models**
   After installing Ollama, pull the required models:
   ```bash
   ollama pull phi-3-mini
   ollama pull llama3.2:3b
   ollama pull llama3.1:8b
   ```

## Installation Steps

### 1. Clone or Download the Project

```bash
git clone <repository-url>
cd local_job_agent
```

Or download and extract the ZIP file.

### 2. Create Virtual Environment

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**Linux/Mac:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Install Playwright Browsers

```bash
playwright install chromium
```

### 5. Configure the Agent

1. Copy the example config:
   ```bash
   cp config.json.example config.json
   ```

2. Edit `config.json` with your details:
   - Job titles you're interested in
   - Locations
   - Path to your resume PDF
   - Your skills
   - Personal information (name, email)
   - Daily application limit

3. Place your resume PDF in the project directory or update the path in config.json

### 6. Verify Ollama is Running

```bash
# Check if Ollama is running
curl http://localhost:11434/api/tags

# Or test a model
ollama run phi-3-mini "Hello"
```

## Running the Agent

```bash
python main.py
```

## Troubleshooting

### Ollama Connection Issues

If you get connection errors:
- Make sure Ollama is running: `ollama serve`
- Check the base URL in `config.json` matches your Ollama setup
- Default is `http://localhost:11434`

### Model Not Found

If a model is not found:
```bash
ollama pull <model-name>
```

### Playwright Issues

If Playwright browser doesn't work:
```bash
playwright install --force chromium
```

### PDF Parsing Issues

Make sure your resume is a valid PDF file. The agent supports:
- PDF files with text (not just images)
- Standard PDF format

## Next Steps

- Read the [README.md](README.md) for usage instructions
- Check [CONTRIBUTING.md](CONTRIBUTING.md) if you want to contribute

