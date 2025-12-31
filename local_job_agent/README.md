# Local AI Job Auto-Apply Agent (CDP + Hybrid Scoring) 🚀

🤖 **Autonomous Multi-Agent System** that finds, scores, and applies to jobs locally using Ollama.

**New in v2.0:**
- **Stealth Connectivity**: Connects to your *existing* Chrome window (Bypasses 2FA/Captchas).
- **Hybrid Discovery**: Uses Regex/Selectors for instant LinkedIn/Naukri results (10x faster).
- **Scoring Engine**: Scores jobs (0-100) against your resume before suggesting application.
- **Validation Layer**: Instantly skips login walls and auth traps.

## 🎯 Problem Statement
Most bots get blocked or spam irrelevant jobs. This agent:
1.  **Stealthy**: "Hijacks" a real browser session to avoid detection.
2.  **Smart**: Scores jobs based on your actual resume skills.
3.  **Local**: Runs 100% on your machine with Ollama.

## 🚀 Quick Start

### 1. Prerequisites
- **Python 3.10+**
- **Ollama** ([Download](https://ollama.ai)) running with models:
  ```bash
  ollama pull deepseek-r1:1.5b
  ollama pull llama3.2:3b
  ```
- **Chrome Browser**

### 2. Installation
```bash
git clone <repo_url>
cd local_job_agent
pip install -r requirements.txt
playwright install chromium
```

### 3. Configuration
Copy `config.json.example` to `config.json` and edit:
```json
{
  "job_titles": ["Software Engineer", "Python Developer"],
  "locations": ["Remote", "New York"],
  "resume_path": "./my_resume.pdf",
  "browser": {
    "use_existing_chrome": true,
    "chrome_debugging_port": 9222
  }
}
```

### 4. Run in Stealth Mode (Recommended) 🕵️‍♂️
1.  **Close Chrome** completely.
2.  **Launch Chrome with Debugging Port**:
    *   **Windows**:
        ```powershell
        "C:\Program Files\Google\Chrome\Application\chrome.exe" --remote-debugging-port=9222 --user-data-dir="C:\chrome-dev-profile"
        ```
    *   **Mac**:
        ```bash
        /Applications/Google\ Chrome.app/Contents/MacOS/Google\ Chrome --remote-debugging-port=9222 --user-data-dir="/tmp/chrome-dev-profile"
        ```
3.  **Log in Manually**: Sign in to LinkedIn or Naukri in this new window.
4.  **Run Agent**:
    ```bash
    python main.py
    ```

## 🛠️ Utility Scripts

All utility scripts are located in `scripts/` and should be run from the project root (`local_job_agent/`):

```bash
# Make sure you're in the project root
cd local_job_agent

# Query database
python scripts/query/query_db.py
python scripts/query/quick_query.py
python scripts/query/show_matched_jobs_summary.py

# Analyze data quality
python scripts/analysis/analyze_data_issues.py

# Export jobs
python scripts/export/export_matched_jobs_csv.py
python scripts/export/get_all_matched_jobs_details.py

# Setup/Configuration
python scripts/setup/setup_models.py
python scripts/setup/update_config.py

# Utilities
python scripts/utils/unlimited_discovery.py  # Enable unlimited discovery mode
python scripts/utils/monitor.py               # Monitor database
python scripts/utils/clear_logs.py            # Clear log files
```

**Important:** Always run scripts from the `local_job_agent/` directory (project root), not from parent directories.

## 📚 Documentation
- [How It Works](docs/HOW_IT_WORKS.md) - Detailed step-by-step guide
- [Architecture](docs/ARCHITECTURE.md) - Technical architecture deep dive
- [Troubleshooting](docs/TROUBLESHOOTING.md) - Common issues and fixes
- [Seed List Usage](docs/SEED_LIST_USAGE.md) - How to manage target companies
- [Organization Guide](docs/ORGANIZATION.md) - Project structure and file organization

For more details, check the `docs/` folder.

## 📊 Output
Jobs are saved to `exports/` as Excel files with Match Scores and Reasoning.

## ⚠️ Disclaimer
Use responsibly. This tool is for educational purposes.

A fully local, open-source AI agent that discovers company career pages from a seed list, intelligently navigates through them using LLM-driven decisions, understands job postings using Ollama LLMs, and applies like a human using a real browser — no cloud, no scraping rules, no XPath hell.

## 🎯 Problem Statement

Most job auto-apply tools:
- Depend on known job boards
- Break on unknown career pages
- Require brittle selectors
- Use cloud LLMs
- Blindly spam applications

This project solves that by using a local reasoning agent that:
- Uses seed list of company career pages (no search engines)
- Intelligently navigates through pages using LLM decisions
- Understands page intent using LLMs
- Applies only to relevant jobs
- Behaves like a real human

## 🧠 Core Idea

Instead of hard-coding selectors or company lists, the agent uses:
- **Ollama local LLMs** for reasoning and navigation decisions
- **Playwright** to browse like a human
- **LLM-based page understanding** instead of scraping rules
- **Step-by-step intelligent navigation** - LLM decides each action
- **Resume-aware job matching**
- **Safe limits and logging**
- **Multi-layer filtering** to exclude job boards and aggregators
- **Access Denied detection** to skip blocked pages gracefully
- **Retry logic** for reliable form submissions

Everything runs locally.

## 🚀 Quick Start

### Prerequisites

1. **Python 3.10+**
2. **Ollama** installed and running ([Install Ollama](https://ollama.ai))
3. **Required Ollama models**:
   - `deepseek-r1:1.5b` (for navigation, link finding, and basic operations)
   - `llama3.2:3b` (for job extraction)
   - `llama3.1:8b` (for cover letter generation, optional)
   
   Download models automatically:
   ```bash
   python setup_models.py
   ```
   
   Or manually:
   ```bash
   ollama pull deepseek-r1:1.5b
   ollama pull llama3.2:3b
   ollama pull llama3.1:8b
   ```

### Installation

```bash
# Clone the repository
git clone <repository-url>
cd local_job_agent

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install Playwright browsers
playwright install chromium
```

### Configuration

1. Create a `config.json` file (see `config.json.example`):

```json
{
  "job_titles": ["Frontend Developer", "Software Engineer"],
  "locations": ["Bangalore", "Hyderabad", "Chennai", "Remote"],
  "resume_path": "./test_resume.txt",
  "skills": ["React", "JavaScript"],
  "max_applications_per_day": 2,
  "ollama_base_url": "http://localhost:11434",
  "models": {
    "navigation": "deepseek-r1:1.5b",
    "page_classifier": "deepseek-r1:1.5b",
    "job_extractor": "llama3.2:3b",
    "resume_parser": "deepseek-r1:1.5b",
    "cover_letter": "llama3.1:8b"
  },
  "use_seed_list": true,
  "seed_list_mode": "only",
  "seed_list_path": "./seed_companies.json",
  "browser": {
    "headless": false,
    "slow_mo": 100,
    "timeout": 90000
  }
}
```

2. Ensure `seed_companies.json` exists with company career page URLs (see `seed_companies.json` for format).

3. Prepare your resume as a PDF or text file.

### 🕵️‍♂️ How to Run in Stealth Mode (Recommended)

To bypass **blocked access**, **CAPTCHAs**, and **2FA login** issues, use the "Connect to Existing Chrome" feature.

1.  **Close all Chrome windows.**
2.  **Open Chrome with Debugging Port**:
    *   **Windows**: Open Command Prompt/Run and paste:
        ```bash
        "C:\Program Files\Google\Chrome\Application\chrome.exe" --remote-debugging-port=9222 --user-data-dir="C:\chrome-dev-profile"
        ```
    *   **Mac**:
        ```bash
        /Applications/Google\ Chrome.app/Contents/MacOS/Google\ Chrome --remote-debugging-port=9222 --user-data-dir="/tmp/chrome-dev-profile"
        ```
3.  **Log in Manually**: Log in to LinkedIn, Naukri, or other sites in this new window.
4.  **Edit `config.json`**:
    ```json
    "browser": {
        "use_existing_chrome": true,
        "chrome_debugging_port": 9222,
        ...
    }
    ```
5.  **Run the Agent**:
    ```bash
    python main.py
    ```
    The agent will take control of your open window!

### Usage

```bash
# Run the multi-agent system
python main.py
```

The agent will:
1. Load seed list of company career pages (400-500 URLs)
2. Generate LinkedIn and Naukri search URLs (if enabled)
3. **Optional - Hybrid Mode**: Use Google Dorks to find ATS job pages (if `discovery_mode: "hybrid"`)
4. Filter URLs using multi-layer defense:
   - URL shape filter (aggregator patterns)
   - Domain blocklist (job boards - optional)
   - ATS system exclusion (optional)
5. For each URL:
   - Navigate to page
   - Extract complete page information (content, links, forms)
   - Ask LLM: "What should I do next?"
   - Execute action (click link, fill search form, extract jobs)
   - Repeat up to 10 navigation steps until jobs found
6. Skip blocked/denied pages gracefully
7. Extract job listings from valid pages
8. Match jobs with your resume (0-1 scale)
9. Score jobs (0-100 scale) with detailed reasoning
10. Export all discovered jobs to Excel
11. Log all discoveries (JSON/SQLite)

**Note:** Currently operates in **discovery-only mode**. Jobs are discovered and logged, but not automatically applied to.

**Discovery Modes:**
- `"seed_only"` (default): Seed list + LinkedIn + Naukri
- `"hybrid"`: Seed list + LinkedIn + Naukri + Google Dorks (finds ATS job pages)

**Key Features**:
- ✅ **Seed List Only**: No search engines, direct access to company pages
- ✅ **LLM-Driven Navigation**: Step-by-step intelligent navigation
- ✅ **Complete Page Context**: LLM sees full page content, all links, all forms
- ✅ **Access Denied Detection**: Skips blocked pages gracefully
- ✅ **Intelligent Form Filling**: Multiple selector strategies, retry logic
- ✅ **Comprehensive Logging**: Detailed timing and progress logs
- ✅ **Retry-Aware Application**: Handles DOM timing issues automatically

## 🏗 Architecture

### Multi-Agent System

```
/agents
 ├─ orchestrator.py      # Coordinates all agents
 ├─ search_agent.py      # Loads seed list URLs
 ├─ filter_agent.py      # Multi-layer URL filtering
 ├─ extract_agent.py     # Intelligent navigation & job extraction
 ├─ match_agent.py       # Resume-aware job matching
 ├─ apply_agent.py       # Form filling & application submission
 └─ memory_agent.py      # Logging & memory

/agent
 ├─ ollama_client.py     # Ollama LLM client
 ├─ browser_agent_async.py # Playwright async automation
 ├─ job_extractor.py     # LLM: extract jobs
 ├─ resume_parser.py     # LLM: parse resume
 ├─ job_matcher.py       # LLM: match jobs to resume
 ├─ application_generator.py # LLM: generate application content
 └─ logger.py            # Local logging
```

### Intelligent Navigation Flow

```
Seed List URL
    ↓
Navigate to URL
    ↓
Extract Page Info (content, links, forms)
    ↓
Ask LLM: "What should I do next?"
    ↓
Execute Action:
  - Click link → Navigate → Repeat
  - Fill search form → Search → Repeat
  - Extract jobs → Match → Apply
  - Skip → Next URL
    ↓
(Repeat up to 10 steps)
```

## 🧠 Ollama Models (Local)

| Task | Model |
|------|-------|
| Navigation & link finding | deepseek-r1:1.5b |
| Page classification | deepseek-r1:1.5b |
| Job extraction | llama3.2:3b |
| Resume parsing | deepseek-r1:1.5b |
| Job matching | deepseek-r1:1.5b |
| Cover letter | llama3.1:8b (optional) |

All models run offline via Ollama.

## 📋 Features

- ✅ **Zero Cloud Dependencies**: Everything runs locally
- ✅ **Seed List Based**: Direct access to company career pages
- ✅ **Intelligent Navigation**: LLM decides how to navigate through pages
- ✅ **Complete Page Context**: LLM sees full page content for better decisions
- ✅ **LLM-Based Understanding**: No brittle selectors
- ✅ **Access Denied Handling**: Gracefully skips blocked pages
- ✅ **Resume-Aware Matching**: Only applies to relevant jobs
- ✅ **Human-Like Behavior**: Random delays, scrolling, natural interactions
- ✅ **Retry Logic**: Handles DOM timing issues automatically
- ✅ **Local Logging**: All attempts saved locally (JSON/SQLite)
- ✅ **Comprehensive Logging**: Detailed timing for each operation
- ✅ **Safe Limits**: Configurable daily application limits

## 🔒 Privacy & Security

- All processing happens locally
- No data sent to cloud services
- Resume and personal information stay on your machine
- Local SQLite/JSON logging

## 📝 License

MIT License - See LICENSE file for details

## 🤝 Contributing

Contributions welcome! Please read CONTRIBUTING.md for guidelines.

## ⚠️ Disclaimer

This tool is for educational purposes. Use responsibly and in accordance with website terms of service. The authors are not responsible for any misuse.

## 📚 Documentation

- **HOW_IT_WORKS.md** - Detailed step-by-step guide
- **ARCHITECTURE.md** - Technical architecture deep dive
- **AGENT_ARCHITECTURE.md** - Multi-agent system design
- **SEED_LIST_USAGE.md** - How to use and manage seed list
- **LLM_NAVIGATION.md** - LLM-driven navigation guide
