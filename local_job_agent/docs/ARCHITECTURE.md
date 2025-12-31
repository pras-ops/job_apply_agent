# Local AI Job Auto-Apply Agent - Architecture & Design

## 🏗️ Project Overview

This is a **fully local, AI-powered job application agent** that discovers company career pages, extracts job listings, matches them to your resume, and automatically applies. It uses **Ollama LLMs** for reasoning and **Playwright** for browser automation.

**Key Principle**: Never discover companies. Always discover job pages directly.

---

## 📐 Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                    User Configuration                         │
│  (config.json: job_titles, locations, resume_path, etc.)     │
└───────────────────────┬─────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────┐
│                  JobApplicationAgent                          │
│              (main.py - Orchestrator)                        │
└───────────────────────┬─────────────────────────────────────┘
                        │
        ┌───────────────┼───────────────┐
        │               │               │
        ▼               ▼               ▼
┌──────────────┐ ┌──────────────┐ ┌──────────────┐
│ Search Phase │ │ Extract Phase│ │ Apply Phase  │
└──────────────┘ └──────────────┘ └──────────────┘
```

---

## 🔄 Complete Workflow

### Phase 1: Initialization
1. **Load Configuration** (`config.json`)
   - Job titles, locations, resume path
   - Ollama models to use
   - Daily discovery limits
   - Personal info (name, email)
   - Seed list path and mode

2. **Initialize Multi-Agent System**
   - **Orchestrator Agent**: Coordinates all agents
   - **Search Agent**: Loads seed list + generates LinkedIn/Naukri URLs
   - **Filter Agent**: Multi-layer URL filtering
   - **Extract Agent**: Intelligent navigation & job extraction
   - **Match Agent**: Resume-aware matching
   - **Scoring Agent**: 0-100 job scoring
   - **Memory Agent**: Logging & tracking
   - **Excel Exporter**: Excel export functionality
   - **Ollama Client**: Connects to local Ollama server
   - **Browser Agent**: Playwright automation

3. **Parse Resume**
   - Uses LLM to extract: skills, experience, education, etc.
   - Stores in `resume_data` for matching

---

### Phase 2: Search & Discovery

#### Step 1: Load Seed List
**Component**: `SearchAgent`

**What it does**:
- Loads company career page URLs from `seed_companies.json`
- Typically 400-500 company URLs
- Direct access to known company pages (no search engines needed)

**Example URLs**:
```python
[
  'https://www.tesla.com/careers',
  'https://www.uber.com/us/en/careers/',
  'https://www.nvidia.com/en-us/about-nvidia/careers/',
  ...
]
```

---

#### Step 2: Generate Job Board URLs (Optional)
**Component**: `JobBoardSearcher` (used by `SearchAgent`)

**What it does**:
- Generates LinkedIn search URLs with filters (job titles, locations, remote, etc.)
- Generates Naukri search URLs with filters
- Only if enabled in config (`include_linkedin`, `include_naukri`)

**Example URLs**:
```python
[
  'https://www.linkedin.com/jobs/search/?keywords=Frontend%20Developer&location=Bangalore',
  'https://www.naukri.com/frontend-developer-jobs-in-bangalore',
  ...
]
```

---

#### Step 2.5: Google Dorks Discovery (Hybrid Mode - Optional)
**Component**: `DiscoveryAgent`

**What it does** (only if `discovery_mode: "hybrid"` in config):
- Builds Google Dork queries targeting ATS domains
- Executes Google searches with advanced operators
- Extracts ATS job URLs from search results
- Bypasses job boards and aggregators

**Supported ATS Domains**:
- greenhouse.io, lever.co, workday.com
- ashbyhq.com, breezy.hr, smartrecruiters.com

**Example Dork Query**:
```
site:greenhouse.io OR site:lever.co ("Frontend Developer" OR "Software Engineer") "Remote"
```

**Features**:
- CAPTCHA detection (skips if detected)
- Rate limiting (5s delay between searches)
- Limited to 3 queries to avoid bans
- Returns up to 10 unique ATS URLs

**Discovery Modes**:
- `"seed_only"` (default): Only uses seed list + job boards
- `"hybrid"`: Seed list + job boards + Google Dorks

---

#### Step 3: Multi-Layer URL Filtering
**Component**: `FilterAgent`

**Layer 0: URL Shape Filter**
- Filters out aggregator patterns (`/jobs?`, `/job-description`)
- Keeps specific career page URLs

**Layer 1: Domain Blocklist** (Optional)
- Blocks: LinkedIn, Indeed, Naukri, Glassdoor, Monster, etc.
- Only if `avoid_job_boards: true` in config

**Layer 2: ATS Blocklist** (Optional)
- Blocks: Workday, Greenhouse, Lever, SuccessFactors, etc.
- Only if `avoid_ATS_only_sites: true` in config

**Result**: Filtered URLs ready for processing

---

### Phase 3: Intelligent Navigation & Job Extraction

#### Step 4: Intelligent Page Navigation
**Component**: `ExtractAgent` with LLM Navigator

**What it does**:
1. Navigates to each filtered URL
2. Extracts complete page information:
   - Full page content (up to 5000 chars)
   - All links (up to 100) with context
   - All form elements (up to 30) with labels
3. Asks LLM: "What should I do next?"
4. Executes action based on LLM decision:
   - **click_link**: Navigate to job listings page
   - **fill_search**: Fill search form with job title + location
   - **extract_jobs**: Extract jobs from current page
   - **skip**: Move to next URL
5. Repeats up to 10 navigation steps per URL

**LLM Decision Example**:
```json
{
  "action": "click_link",
  "target": "https://company.com/careers/jobs",
  "reasoning": "Found 'View Jobs' link that leads to job listings",
  "confidence": 0.90
}
```

**Navigation Features**:
- Progressive scrolling to reveal hidden content
- Fuzzy button matching (25+ job navigation labels)
- Auto-detect and fill search forms
- Auto-apply filters (location, remote, etc.)
- Content load validation (ensures page fully loaded)

---

#### Step 5: Extract Job Details
**Component**: `JobExtractor` (LLM-based)

**What it does**:
1. Uses LLM to extract structured job data from page content
2. Extracts:
   - Job title
   - Company name
   - Location
   - Description
   - Requirements/skills
   - Job URL
   - Source (career_page, linkedin, naukri)

**LLM Output Format**:
```json
{
  "company": "StartupX",
  "career_page_url": "https://startupx.io/careers",
  "jobs": [
    {
      "title": "Frontend Engineer",
      "company": "StartupX",
      "location": "Remote",
      "url": "https://startupx.io/careers/frontend-engineer",
      "description": "We're looking for...",
      "requirements": ["React", "JavaScript", "3+ years"],
      "source": "career_page"
    }
  ]
}
```

---

### Phase 4: Job Matching & Scoring

#### Step 6: Match Jobs with Resume
**Component**: `MatchAgent`

**What it does**:
1. For each job, uses LLM to score match against resume
2. Compares:
   - Required skills vs. resume skills
   - Experience level
   - Location preferences
   - Job type (remote/onsite)

**Decision**: Only jobs with `match_score >= min_match_score` (default: 0.7) proceed

---

#### Step 7: Score Jobs (0-100 Scale)
**Component**: `ScoringAgent`

**What it does**:
1. Uses LLM to score each matched job on 0-100 scale
2. Scoring criteria:
   - 90-100: Perfect match (Skills & Experience align perfectly)
   - 70-89: Good match (Most skills match, experience fits)
   - 50-69: Weak match (Some skills match, title fits)
   - 0-49: Irrelevant

**LLM Output**:
```json
{
  "score": 85,
  "reasoning": "Candidate knows React and Python which are required. 5 years experience matches requirement. Remote location preferred."
}
```

**Example Output**:
```python
{
  "title": "Frontend Engineer",
  "company": "StartupX",
  "match_score": 0.85,  # From MatchAgent (0-1 scale)
  "score": 85,          # From ScoringAgent (0-100 scale)
  "reasoning": "Strong React match (5 years experience)..."
}
```

---

### Phase 5: Logging & Export

#### Step 8: Log Discovered Jobs
**Component**: `MemoryAgent`

**What it does**:
1. Stores discovered jobs in:
   - **JSON**: `./logs/applications_YYYY-MM-DD.json`
   - **SQLite**: `./logs/applications.db` (optional)

2. Logs:
   - Job title, company, URL
   - Status: `"discovered"` (not "submitted")
   - Match score (0-1) and score (0-100)
   - Source (career_page, linkedin, naukri)
   - Timestamp
   - Reasoning

**Note**: Currently in discovery-only mode. No applications are submitted.

---

#### Step 9: Export to Excel
**Component**: `ExcelExporter`

**What it does**:
1. Exports all discovered jobs to Excel file
2. Excel columns:
   - Job Title, Company, Location
   - Job URL (clickable link)
   - Match Score (0-100)
   - Description, Requirements, Skills
   - Experience, Salary, Job Type
   - Posted Date, Source, Discovered Date
   - Status

3. File saved to: `./exports/jobs_YYYY-MM-DD_HH-MM-SS.xlsx`

**Features**:
- Auto-adjusted column widths
- Frozen header row
- Bold headers
- Clickable job URLs
- Timestamped filenames

---

## 🧩 Component Details

### Core Components (`agent/`)

1. **OllamaClient** (`agent/ollama_client.py`)
   - Wrapper for Ollama LLM API
   - Model caching (reuses connections)
   - JSON parsing (handles code blocks)
   - Temperature control (0.1 for consistency)

2. **BrowserAgentAsync** (`agent/browser_agent_async.py`)
   - Playwright async browser automation
   - Human-like delays and scrolling
   - Multiple selector strategies
   - Auto-skip for CAPTCHA/login/ATS
   - Progressive scrolling for lazy-loaded content

3. **JobExtractor** (`agent/job_extractor.py`)
   - LLM-based job extraction
   - Models: `llama3.2:3b`
   - Extracts structured job data from any page layout

4. **ResumeParser** (`agent/resume_parser.py`)
   - Parses resume (PDF/TXT) to extract skills/experience
   - Models: `deepseek-r1:1.5b`
   - Output: Structured resume data

5. **JobMatcher** (`agent/job_matcher.py`)
   - Scores jobs against resume (0-1 scale)
   - Models: `deepseek-r1:1.5b`
   - Filters jobs below threshold

6. **ApplicationGenerator** (`agent/application_generator.py`)
   - Generates cover letter and form answers (currently unused)
   - Models: `llama3.1:8b` (larger model for quality)

7. **Logger** (`agent/logger.py`)
   - Logs all discovered jobs
   - Formats: JSON or SQLite
   - Features: Daily limit tracking

### Multi-Agent System (`agents/`)

1. **OrchestratorAgent** (`agents/orchestrator.py`)
   - Coordinates all sub-agents
   - Manages agentic loop
   - Tracks session statistics

2. **SearchAgent** (`agents/search_agent.py`)
   - Loads seed list URLs
   - Generates LinkedIn/Naukri URLs
   - Returns candidate URLs

3. **FilterAgent** (`agents/filter_agent.py`)
   - Multi-layer URL filtering (Layer 0, 1, 2)
   - Page ownership classification (Layer 3)
   - Returns filtered URLs

4. **ExtractAgent** (`agents/extract_agent.py`)
   - Intelligent navigation (LLM-driven)
   - Job extraction from pages
   - Handles up to 10 navigation steps per URL

5. **MatchAgent** (`agents/match_agent.py`)
   - Matches jobs to resume
   - Filters by min_match_score threshold

6. **ScoringAgent** (`agents/scoring_agent.py`)
   - Scores jobs on 0-100 scale
   - Models: `deepseek-r1:1.5b`
   - Provides detailed reasoning

7. **MemoryAgent** (`agents/memory_agent.py`)
   - Logs all discovered jobs
   - Tracks application history
   - Provides statistics

8. **ExcelExporter** (`agents/excel_exporter.py`)
   - Exports jobs to Excel format
   - Includes all job details
   - Auto-formatted with clickable links

9. **JobBoardSearcher** (`agents/job_board_searcher.py`)
   - Generates LinkedIn search URLs
   - Generates Naukri search URLs
   - Supports multiple filters

---

## 🔐 Multi-Layer Filtering System

### Layer 0: URL Shape Filter
**When**: Before visiting pages
**What**: Filters out aggregator patterns
- Blocks: `/jobs?`, `/job-description`, generic listing patterns
- Keeps: Specific career page URLs

### Layer 1: Domain Blocklist (Optional)
**When**: Before visiting pages
**What**: Blocks known job boards (if enabled)
- LinkedIn, Indeed, Naukri, Glassdoor, Monster, etc.
- Controlled by `avoid_job_boards` in config

### Layer 2: ATS Blocklist (Optional)
**When**: Before visiting pages
**What**: Blocks ATS systems (if enabled)
- Workday, Greenhouse, Lever, SuccessFactors, etc.
- Controlled by `avoid_ATS_only_sites` in config

### Layer 3: LLM Ownership Classifier
**When**: After visiting pages
**What**: LLM determines if page is company-owned
- Confidence threshold: 0.6
- Checks for company branding, "About Us", etc.

**Result**: Only genuine company career pages proceed

**Note**: Job boards (LinkedIn, Naukri) can be included if configured, but are processed differently than career pages.

---

## 📊 Data Flow

```
Config → Resume Parse → Initialize Agents
                           ↓
                    Seed List + Job Board URLs
                           ↓
                    Multi-Layer Filter (0, 1, 2)
                           ↓
                    Visit Pages (Intelligent Navigation)
                           ↓
                    Layer 3 Classifier
                           ↓
                    Job Extractor (LLM-based)
                           ↓
                    Job Matcher (0-1 scale)
                           ↓
                    Scoring Agent (0-100 scale)
                           ↓
                    Memory Agent (Log to JSON/SQLite)
                           ↓
                    Excel Exporter (Export to Excel)
                           ↓
                    Complete (Discovery Only - No Applications)
```

---

## 🎯 Key Design Decisions

### 1. **Never Discover Companies**
- **Why**: Company names are outputs, not inputs
- **How**: Search for job pages directly using operators

### 2. **LLM-Based Understanding**
- **Why**: No brittle XPath/CSS selectors
- **How**: LLM reads page content and extracts structured data

### 3. **3-Layer Defense**
- **Why**: Search engines favor job boards
- **How**: Hard filters + LLM classification

### 4. **Resume-Aware Matching**
- **Why**: Only apply to relevant jobs
- **How**: LLM scores each job against resume

### 5. **Human-Like Behavior**
- **Why**: Avoid detection
- **How**: Random delays, scrolling, visibility checks

### 6. **Auto-Skip Complex Pages**
- **Why**: CAPTCHA/ATS are not worth the effort
- **How**: Detect and skip automatically

---

## 🚀 Execution Flow

### Startup Sequence
1. Load `config.json`
2. Connect to Ollama (verify running)
3. Parse resume (extract skills/experience)
4. Initialize all agents
5. Start browser (Playwright)

### Main Loop
1. Generate 15 search queries
2. For each query:
   - Search DuckDuckGo/Brave
   - Collect URLs
   - Apply Layer 1 & 2 filters
3. For each filtered URL (max 30):
   - Visit page
   - Layer 3 classification
   - Job validation
   - Extract jobs
   - Filter & deduplicate
4. Match all jobs with resume
5. For each matched job (up to daily limit):
   - Generate application content
   - Auto-apply via browser
   - Log result

### Shutdown Sequence
1. Stop browser
2. Save logs
3. Display summary

---

## 📁 File Structure

```
local_job_agent/
├── main.py                          # Main orchestrator (entry point)
├── config.json                      # User configuration
├── agents/                          # Multi-agent system
│   ├── orchestrator.py             # Coordinates all agents
│   ├── search_agent.py             # Discovers URLs (seed list + job boards)
│   ├── filter_agent.py             # Multi-layer URL filtering
│   ├── extract_agent.py            # Intelligent navigation & job extraction
│   ├── match_agent.py              # Resume-aware job matching
│   ├── scoring_agent.py            # 0-100 job scoring
│   ├── apply_agent.py              # Form filling & application (disabled)
│   ├── memory_agent.py             # Logging & memory
│   ├── excel_exporter.py           # Excel export functionality
│   └── job_board_searcher.py       # LinkedIn/Naukri URL generation
├── agent/                           # Core components
│   ├── ollama_client.py            # Ollama API wrapper
│   ├── browser_agent_async.py      # Playwright async automation
│   ├── job_extractor.py            # LLM: extract jobs
│   ├── resume_parser.py            # LLM: parse resume
│   ├── job_matcher.py              # LLM: match jobs to resume
│   ├── application_generator.py    # LLM: generate application content
│   └── logger.py                   # Local logging
├── exports/                         # Excel exports
├── logs/                            # Application logs
├── seed_companies.json              # Seed list of company URLs
└── test_resume.txt                  # Sample resume
```

---

## 🔧 Configuration

### `config.json` Structure
```json
{
  "job_titles": ["Frontend Developer", "Software Engineer"],
  "locations": ["Remote", "Bangalore", "Hyderabad"],
  "resume_path": "./test_resume.txt",
  "skills": ["React", "JavaScript", "TypeScript"],
  "max_applications_per_day": 2,
  "min_match_score": 0.6,
  "ollama_base_url": "http://localhost:11434",
  "models": {
    "navigation": "deepseek-r1:1.5b",
    "page_classifier": "deepseek-r1:1.5b",
    "job_extractor": "llama3.2:3b",
    "resume_parser": "deepseek-r1:1.5b",
    "job_matcher": "deepseek-r1:1.5b",
    "cover_letter": "llama3.1:8b"
  },
  "use_seed_list": true,
  "seed_list_path": "./seed_companies.json",
  "seed_list_mode": "primary",
  "filtering": {
    "avoid_ATS_only_sites": false,
    "avoid_job_boards": false,
    "avoid_enterprise_sites": true,
    "include_linkedin": true,
    "include_naukri": true
  },
  "browser": {
    "headless": false,
    "slow_mo": 100,
    "timeout": 90000,
    "network_idle_timeout": 45000,
    "stealth_mode": true
  },
  "export_dir": "./exports",
  "logging": {
    "format": "json",
    "database_path": "./logs/applications.db"
  },
  "personal_info": {
    "name": "John Doe",
    "email": "john.doe@example.com"
  }
}
```

---

## 🎨 Key Features

### ✅ What It Does Well
1. **Seed List Discovery**: Direct access to 400-500 company career pages
2. **Job Board Support**: LinkedIn and Naukri job discovery
3. **Intelligent Navigation**: LLM-driven step-by-step navigation (up to 10 steps)
4. **Smart Filtering**: Multi-layer defense removes irrelevant pages
5. **Resume-Aware Matching**: Only discovers relevant jobs (0-100 scoring)
6. **Excel Export**: All discovered jobs exported with full details
7. **Human-Like Behavior**: Random delays, scrolling, natural interactions
8. **Comprehensive Logging**: Every discovery logged (JSON/SQLite)
9. **Source Tracking**: Know where each job came from (career_page, linkedin, naukri)

### ⚠️ What It Skips
1. **CAPTCHA Pages**: Auto-detected and skipped
2. **Login Required**: Auto-detected and skipped
3. **External ATS**: Auto-detected and skipped (if configured)
4. **Multi-Step Wizards**: Too complex, skipped
5. **Enterprise Sites**: Often blocked, skipped (if configured)
6. **Applications**: Currently in discovery-only mode (no auto-apply)

---

## 🔄 Current Status

### ✅ Implemented
- Seed list loading (400-500 company URLs)
- LinkedIn and Naukri job board support
- Multi-layer URL filtering (Layer 0, 1, 2, 3)
- LLM-based intelligent navigation
- Step-by-step page navigation (up to 10 steps)
- Complete page context extraction
- Job extraction and validation
- Resume-aware matching with 0-100 scoring
- Excel export with full job details
- Comprehensive logging (JSON/SQLite)
- Discovery-only mode (no applications)
- Source tracking (career_page, linkedin, naukri)

### 🚀 Ready to Use
The agent is fully functional and ready to:
1. Discover company career pages from seed list
2. Discover jobs from LinkedIn and Naukri
3. Intelligently navigate through career pages
4. Extract job listings
5. Score jobs against resume (0-100 scale)
6. Export all discovered jobs to Excel
7. Log all discoveries for review

**Note:** Currently operates in discovery-only mode. Applications are disabled.

---

## 📈 Performance Characteristics

- **Seed URLs**: 400-500 company career pages loaded
- **Job Board URLs**: 8-16 URLs generated (LinkedIn + Naukri)
- **URLs After Filtering**: Varies based on config
- **Pages Visited**: Up to 20 per iteration (configurable)
- **Navigation Steps**: Up to 10 per URL
- **LLM Calls per Page**: 2-4 (navigation decision, job extraction, scoring)
- **Processing Time**: ~30-90 seconds per URL (including navigation)
- **Total Time**: ~10-30 minutes for processing 20 URLs
- **Output**: Excel file with all discovered jobs

---

## 🎓 Learning from Reference Projects

### From `jobber`:
- Scroll into view before interaction
- Multiple selector strategies
- JavaScript click fallback

### From `Auto_job_applier_linkedIn`:
- Scrolling to trigger lazy loading
- Multiple wait strategies
- Better error handling

### From `Jobs_Applier_AI_Agent_AIHawk`:
- Resume parsing structure
- Application content generation

---

This architecture ensures the agent is **robust**, **intelligent**, and **human-like** while maintaining **safety** through limits and auto-skip mechanisms.

