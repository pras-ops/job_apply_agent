# Model Configuration Guide

## Overview

This project uses different Ollama models for different tasks, optimized for performance and accuracy:

- **Advanced Models (llama3.1:8b)**: Used for complex reasoning tasks
- **Efficient Models (deepseek-r1:1.5b)**: Used for fast, basic tasks
- **Medium Models (llama3.2:3b)**: Used for balanced performance tasks

## Model Assignments

### Advanced Models (llama3.1:8b)
Used for tasks requiring deep understanding and reasoning:

- **`resume_parser`**: Parsing and extracting information from resumes
- **`question_answering`**: Answering job application questions intelligently
- **`cover_letter`**: Generating personalized cover letters

### Efficient Models (deepseek-r1:1.5b)
Used for fast, basic tasks that don't require deep reasoning:

- **`navigation`**: Basic navigation decisions (finding links, clicking buttons)
- **`page_classifier`**: Classifying page types (career page, job listing, etc.)
- **`link_matching`**: Matching and finding links on pages

### Medium Models (llama3.2:3b)
Used for balanced performance tasks:

- **`job_extractor`**: Extracting job information from pages

## Configuration

Models are configured in `config.json`:

```json
{
  "models": {
    "navigation": "deepseek-r1:1.5b",
    "page_classifier": "deepseek-r1:1.5b",
    "link_matching": "deepseek-r1:1.5b",
    "job_extractor": "llama3.2:3b",
    "resume_parser": "llama3.1:8b",
    "question_answering": "llama3.1:8b",
    "cover_letter": "llama3.1:8b"
  }
}
```

## Model Selection Strategy

### Why This Configuration?

1. **Fast Tasks → Small Models**: Navigation and link matching are simple tasks that benefit from speed. Deepseek-R1 (1.5B) is perfect for these.

2. **Complex Tasks → Large Models**: Resume parsing and question answering require understanding context and generating accurate responses. Llama3.1 (8B) provides better quality.

3. **Balanced Tasks → Medium Models**: Job extraction needs to understand structure but doesn't need deep reasoning. Llama3.2 (3B) provides good balance.

## Changing Models

To use different models, edit `config.json`:

```json
{
  "models": {
    "resume_parser": "llama3.1:70b",  // Use larger model for better accuracy
    "question_answering": "mistral:7b",  // Use different model
    "navigation": "deepseek-r1:1.5b"  // Keep fast model for basic tasks
  }
}
```

**Note**: Make sure the models are installed in Ollama:
```bash
ollama pull llama3.1:8b
ollama pull deepseek-r1:1.5b
ollama pull llama3.2:3b
```

## Performance Considerations

- **Small Models (1.5B)**: Fast, low memory, good for simple tasks
- **Medium Models (3B)**: Balanced speed/quality, good for extraction
- **Large Models (8B+)**: Slower, higher memory, better quality for complex tasks

## Recommended Models

### For Better Quality (if you have GPU/RAM):
- `resume_parser`: `llama3.1:8b` or `mistral:7b`
- `question_answering`: `llama3.1:8b` or `qwen2.5:7b`
- `cover_letter`: `llama3.1:8b` or `mistral:7b`

### For Faster Performance:
- `navigation`: `deepseek-r1:1.5b` (already optimal)
- `page_classifier`: `deepseek-r1:1.5b` (already optimal)
- `link_matching`: `deepseek-r1:1.5b` (already optimal)

### For Balanced Performance:
- `job_extractor`: `llama3.2:3b` or `qwen2.5:3b`

## Model Availability

Check available models:
```bash
ollama list
```

Pull required models:
```bash
ollama pull deepseek-r1:1.5b
ollama pull llama3.2:3b
ollama pull llama3.1:8b
```

Or use the setup script:
```bash
python scripts/setup/setup_models.py
```

