# Contributing to Local AI Job Auto-Apply Agent

Thank you for your interest in contributing! This document provides guidelines for contributing to the project.

## Getting Started

1. Fork the repository
2. Clone your fork: `git clone <your-fork-url>`
3. Create a virtual environment: `python -m venv venv`
4. Install dependencies: `pip install -r requirements.txt`
5. Install Playwright: `playwright install chromium`

## Development Guidelines

### Code Style

- Follow PEP 8 style guide
- Use type hints where possible
- Add docstrings to functions and classes
- Keep functions focused and single-purpose

### Testing

- Test your changes locally before submitting
- Ensure Ollama is running and models are available
- Test with different resume formats and job sites

### Pull Request Process

1. Create a feature branch: `git checkout -b feature/your-feature-name`
2. Make your changes
3. Test thoroughly
4. Commit with clear messages: `git commit -m "Add feature: description"`
5. Push to your fork: `git push origin feature/your-feature-name`
6. Open a Pull Request

### Areas for Contribution

- Improving LLM prompts for better accuracy
- Adding support for more search engines
- Enhancing browser automation reliability
- Adding support for more ATS systems
- Improving error handling and recovery
- Documentation improvements
- Performance optimizations

## Questions?

Open an issue for questions or discussions about contributions.

