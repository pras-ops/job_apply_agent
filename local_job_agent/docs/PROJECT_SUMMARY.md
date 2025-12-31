# Project Summary: Local AI Job Auto-Apply Agent

## Overview

This project is a fully local, open-source AI agent that automates job applications by:
- Discovering unknown company career pages using LLM-generated search queries
- Understanding page content using Ollama LLMs (no brittle selectors)
- Matching jobs with your resume intelligently
- Applying to jobs like a human using Playwright browser automation

## Key Features

### 🧠 LLM-Powered Intelligence
- **Search Agent**: Generates diverse search queries using Ollama
- **Page Classifier**: Determines if a page is a career page using LLM reasoning
- **Job Extractor**: Extracts job listings from any career page layout (no XPath/CSS selectors)
- **Resume Parser**: Parses resume PDF and extracts structured information
- **Job Matcher**: Calculates match scores between jobs and resume
- **Application Generator**: Generates cover letters and form answers

### 🌐 Browser Automation
- **Playwright-based**: Human-like browser interactions
- **Smart Form Filling**: Uses semantic selectors (get_by_label, get_by_role)
- **Human Behavior**: Random delays, scrolling, natural interactions
- **CAPTCHA Detection**: Automatically skips pages with CAPTCHA

### 📊 Local Logging
- **JSON/SQLite**: All applications logged locally
- **No Cloud**: Everything stays on your machine
- **Daily Limits**: Configurable application limits

## Architecture

```
main.py
  └── JobApplicationAgent (orchestrator)
      ├── SearchAgent (generates queries)
      ├── BrowserAgent (Playwright automation)
      ├── PageClassifier (LLM: is this a career page?)
      ├── JobExtractor (LLM: extract jobs)
      ├── ResumeParser (LLM: parse resume)
      ├── JobMatcher (LLM: match jobs with resume)
      ├── ApplicationGenerator (LLM: generate content)
      └── ApplicationLogger (local logging)
```

## Technology Stack

- **Python 3.10+**: Core language
- **Ollama**: Local LLM inference
- **LangChain**: LLM integration
- **Playwright**: Browser automation
- **PDF Plumber**: Resume parsing
- **SQLite/JSON**: Local logging

## Models Used

| Task | Model | Size |
|------|-------|------|
| Page Classification | phi-3-mini | ~2.3B |
| Job Extraction | llama3.2:3b | ~2B |
| Resume Parsing | phi-3-mini | ~2.3B |
| Cover Letter | llama3.1:8b | ~4.7B |

All models run locally via Ollama.

## Workflow

1. **Search Query Generation**: LLM generates diverse search queries
2. **Career Page Discovery**: Browser searches and visits results
3. **Page Classification**: LLM determines if page is a career page
4. **Job Extraction**: LLM extracts job listings (no selectors needed)
5. **Resume Matching**: LLM calculates match scores
6. **Application Generation**: LLM generates application content
7. **Browser Application**: Playwright fills forms and submits
8. **Local Logging**: All attempts saved locally

## Key Differentiators

1. **No Scraping Rules**: Uses LLM reasoning instead of brittle selectors
2. **Unknown Career Pages**: Discovers pages you've never seen
3. **Fully Local**: No cloud dependencies, all processing local
4. **Resume-Aware**: Only applies to relevant jobs
5. **Human-Like**: Natural browser behavior

## File Structure

```
local_job_agent/
├── agent/
│   ├── __init__.py
│   ├── ollama_client.py          # Ollama LLM client
│   ├── search_agent.py            # Search query generation
│   ├── page_classifier.py        # Career page classification
│   ├── job_extractor.py          # Job extraction
│   ├── resume_parser.py          # Resume parsing
│   ├── job_matcher.py            # Job-resume matching
│   ├── application_generator.py  # Application content generation
│   ├── browser_agent.py          # Playwright automation
│   └── logger.py                 # Local logging
├── main.py                        # Main orchestrator
├── config.json.example           # Configuration template
├── requirements.txt               # Python dependencies
├── README.md                      # Main documentation
├── INSTALL.md                     # Installation guide
└── CONTRIBUTING.md                # Contribution guidelines
```

## Configuration

Key configuration options in `config.json`:
- Job titles and locations to search for
- Resume path
- Skills list
- Daily application limit
- Minimum match score threshold
- Ollama models to use
- Search engines (DuckDuckGo, Brave)
- Job boards to avoid

## Usage

1. Install Ollama and pull required models
2. Configure `config.json` with your details
3. Place resume PDF in project directory
4. Run: `python main.py`

## Future Enhancements

Potential improvements:
- Support for more search engines
- Better ATS system handling
- Multi-step application flow support
- Enhanced error recovery
- Resume customization per job
- Application status tracking

## References

This project was inspired by and references patterns from:
- ApplyWizard (LangChain + AgentQL)
- Auto_job_applier_linkedIn (Selenium-based)
- EasyApplyJobsBot (LinkedIn automation)
- jobber (Playwright + LLM agents)
- Jobs_Applier_AI_Agent_AIHawk (Ollama support)

## License

MIT License - See LICENSE file

