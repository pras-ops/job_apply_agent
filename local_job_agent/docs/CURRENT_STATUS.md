# Current Project Status

**Last Updated:** January 2025

## 🎯 Project Overview

This is a **fully local, AI-powered job discovery agent** that finds and scores jobs from company career pages, LinkedIn, and Naukri. It uses Ollama LLMs for reasoning and Playwright for browser automation.

## ✅ Current Features

### Core Functionality
- ✅ **Seed List Discovery**: Loads 400-500 company career page URLs
- ✅ **Job Board Support**: LinkedIn and Naukri job discovery
- ✅ **Google Dorks Discovery** (Hybrid Mode): Finds ATS job pages using Google search operators
- ✅ **Intelligent Navigation**: LLM-driven step-by-step navigation (up to 10 steps per URL)
- ✅ **Multi-Layer Filtering**: URL shape, domain blocklist, ATS exclusion, LLM ownership classification
- ✅ **Job Extraction**: LLM-based extraction from any page layout
- ✅ **Resume Matching**: Scores jobs against resume (0-1 scale)
- ✅ **Job Scoring**: Detailed 0-100 scoring with reasoning
- ✅ **Excel Export**: Exports all discovered jobs with full details
- ✅ **Comprehensive Logging**: JSON and SQLite logging
- ✅ **Source Tracking**: Tracks where each job came from (career_page, linkedin, naukri, ats)

### Technical Features
- ✅ **Progressive Scrolling**: Reveals lazy-loaded content
- ✅ **Fuzzy Button Matching**: 25+ job navigation labels
- ✅ **Auto-Search Forms**: Automatically fills and submits search forms
- ✅ **Auto-Filters**: Applies location/remote filters automatically
- ✅ **Content Validation**: Ensures pages are fully loaded before extraction
- ✅ **Access Denied Detection**: Gracefully skips blocked pages
- ✅ **Human-Like Behavior**: Random delays, scrolling, natural interactions

## ⚠️ Current Limitations

### Known Issues
1. **Playwright Connection Errors**: Socket connection errors may occur during long-running sessions
   - **Workaround**: Restart the application if errors persist
   - **Status**: Under investigation

2. **Discovery-Only Mode**: Applications are currently disabled
   - Jobs are discovered and logged, but not automatically applied to
   - Excel export provides all job details for manual review

3. **Model Requirements**: Requires specific Ollama models
   - `deepseek-r1:1.5b` (navigation, classification, matching)
   - `llama3.2:3b` (job extraction)
   - `llama3.1:8b` (optional, for cover letters)

### What It Doesn't Do
- ❌ **Auto-Apply**: Applications are disabled (discovery-only mode)
- ❌ **Search Engine Queries**: No longer uses DuckDuckGo/Brave search
- ❌ **Cloud Services**: Everything runs locally (no cloud dependencies)

## 📊 Current Architecture

### Entry Point
- **Main File**: `main.py` (not `main_agentic.py`)
- **Configuration**: `config.json`
- **Resume**: `test_resume.txt` (or path specified in config)

### Multi-Agent System
```
OrchestratorAgent
├── SearchAgent (seed list + job boards)
├── DiscoveryAgent (Google Dorks - optional, hybrid mode)
├── FilterAgent (multi-layer filtering)
├── ExtractAgent (intelligent navigation)
├── MatchAgent (resume matching)
├── ScoringAgent (0-100 scoring)
├── MemoryAgent (logging)
└── ExcelExporter (Excel export)
```

### Models Used
| Task | Model | Purpose |
|------|-------|---------|
| Navigation | deepseek-r1:1.5b | LLM-driven navigation decisions |
| Page Classification | deepseek-r1:1.5b | Ownership classification |
| Job Extraction | llama3.2:3b | Extract structured job data |
| Resume Parsing | deepseek-r1:1.5b | Parse resume to extract skills |
| Job Matching | deepseek-r1:1.5b | Match jobs to resume (0-1 scale) |
| Job Scoring | deepseek-r1:1.5b | Score jobs (0-100 scale) |
| Cover Letter | llama3.1:8b | Generate cover letters (unused) |

## 📁 File Structure

```
local_job_agent/
├── main.py                    # Entry point
├── config.json                 # Configuration
├── seed_companies.json         # Seed list (400-500 URLs)
├── test_resume.txt             # Sample resume
├── agents/                     # Multi-agent system
│   ├── orchestrator.py
│   ├── search_agent.py
│   ├── filter_agent.py
│   ├── extract_agent.py
│   ├── match_agent.py
│   ├── scoring_agent.py
│   ├── memory_agent.py
│   ├── excel_exporter.py
│   └── job_board_searcher.py
├── agent/                      # Core components
│   ├── ollama_client.py
│   ├── browser_agent_async.py
│   ├── job_extractor.py
│   ├── resume_parser.py
│   ├── job_matcher.py
│   └── logger.py
├── exports/                    # Excel exports
├── logs/                       # Application logs
└── docs/                       # Documentation
```

## 🚀 How to Run

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   playwright install chromium
   ```

2. **Setup Ollama Models**:
   ```bash
   python setup_models.py
   # Or manually:
   ollama pull deepseek-r1:1.5b
   ollama pull llama3.2:3b
   ollama pull llama3.1:8b
   ```

3. **Configure**:
   - Edit `config.json` with your job titles, locations, resume path
   - Ensure `seed_companies.json` exists

4. **Run**:
   ```bash
   python main.py
   ```

## 📤 Output

### Console Output
- Real-time progress updates
- Discovered jobs with scores
- Session summary statistics

### Excel Export
- **Location**: `./exports/jobs_YYYY-MM-DD_HH-MM-SS.xlsx`
- **Columns**: Job Title, Company, Location, URL, Match Score, Description, Requirements, Skills, Experience, Salary, Job Type, Posted Date, Source, Discovered Date, Status
- **Features**: Auto-formatted, clickable links, frozen headers

### Logs
- **JSON**: `./logs/applications_YYYY-MM-DD.json`
- **SQLite**: `./logs/applications.db` (optional)

## 🔧 Configuration

### Key Settings in `config.json`

```json
{
  "job_titles": ["Frontend Developer", "Software Engineer"],
  "locations": ["Remote", "Bangalore"],
  "resume_path": "./test_resume.txt",
  "min_match_score": 0.6,
  "use_seed_list": true,
  "seed_list_path": "./seed_companies.json",
  "discovery_mode": "seed_only",
  "filtering": {
    "include_linkedin": true,
    "include_naukri": true,
    "avoid_job_boards": false,
    "avoid_ATS_only_sites": false
  },
  "export_dir": "./exports"
}
```

**Discovery Modes**:
- `"seed_only"` (default): Seed list + LinkedIn + Naukri
- `"hybrid"`: Seed list + LinkedIn + Naukri + Google Dorks

## 📈 Performance

- **Seed URLs**: 400-500 loaded
- **Job Board URLs**: 8-16 generated (LinkedIn + Naukri)
- **Google Dorks URLs** (hybrid mode): 5-15 ATS URLs found
- **Pages Processed**: Up to 20 per iteration
- **Navigation Steps**: Up to 10 per URL
- **Processing Time**: ~30-90 seconds per URL
- **Total Time**: ~10-30 minutes for 20 URLs
- **Output**: Excel file with all discovered jobs

## 🐛 Known Issues

1. **Socket Connection Errors**: Playwright may show connection errors during long sessions
   - **Impact**: May interrupt processing
   - **Workaround**: Restart application

2. **Model Availability**: Requires specific Ollama models
   - **Impact**: Won't work without models
   - **Solution**: Run `python setup_models.py`

3. **Browser Compatibility**: Requires Chromium (via Playwright)
   - **Impact**: May not work on all systems
   - **Solution**: Run `playwright install chromium`

## 🔮 Future Enhancements

- [ ] Re-enable auto-apply functionality
- [ ] Fix Playwright connection stability
- [ ] Add more job board support
- [ ] Improve error handling and recovery
- [ ] Add parallel processing for faster discovery
- [ ] Add web UI for job review
- [ ] Add email notifications for high-scoring jobs

## 📝 Notes

- **Discovery-Only**: Currently focuses on discovery, not application
- **Local Processing**: All LLM processing happens locally via Ollama
- **Privacy**: No data sent to cloud services
- **Excel Export**: Primary output format for job review
- **Source Tracking**: Helps identify where jobs were found

## 🆘 Troubleshooting

### Ollama Not Running
```bash
# Check if Ollama is running
curl http://localhost:11434/api/tags

# Start Ollama if needed
ollama serve
```

### Models Not Found
```bash
# Download required models
python setup_models.py
```

### Playwright Issues
```bash
# Reinstall Playwright browsers
playwright install chromium
```

### Import Errors
```bash
# Install dependencies
pip install -r requirements.txt
```

## 📚 Documentation

- **HOW_IT_WORKS.md**: Detailed step-by-step guide
- **ARCHITECTURE.md**: Technical architecture deep dive
- **AGENT_ARCHITECTURE.md**: Multi-agent system design
- **DISCOVERY_AGENT.md**: Google Dorks discovery feature (NEW)
- **DISCOVERY_ONLY_MODE.md**: Discovery mode details
- **LINKEDIN_NAUKRI_EXCEL.md**: Job board and Excel export details
- **TROUBLESHOOTING.md**: Common issues and fixes

