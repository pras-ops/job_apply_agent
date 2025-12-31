# Multi-Agent Architecture

## Overview

The job application system is now organized as a **multi-agent autonomous system** where each agent has specific responsibilities and can make decisions independently.

## Architecture Diagram

```
              +------------------------+
              |  Orchestrator Agent    |
              | (Goal: Apply to Jobs)  |
              +-----------+------------+
                          |
        +-----------------+-----------------+
        |                 |                 |
+-------v-----+   +-------v------+   +------v------+
|Search Agent|   |Filter Agent  |   |Extract Agent|
|(query+web) |   |(LLM+rules)  |   |(job extract)|
+------------+   +-------------+   +------------+
        |                 |                 |
        +-----------------+-----------------+
                          |
        +-----------------+-----------------+
        |                 |                 |
+-------v-----+   +-------v------+   +------v------+
|Match Agent  |   |Apply Agent   |   |Memory Agent |
|(resume match)|   |(Playwright)  |   |(logging)    |
+------------+   +-------------+   +------------+
```

## Agent Responsibilities

### 1. Orchestrator Agent (`agents/orchestrator.py`)
**High-level coordinator**

- **Goal**: Apply to relevant jobs based on resume and conditions
- **Responsibilities**:
  - Coordinate all sub-agents
  - Manage agentic loop
  - Track session statistics
  - Handle goal constraints (daily limits, etc.)

**Key Methods**:
- `run()`: Main orchestrator loop
- `_print_session_summary()`: Display statistics

---

### 2. Search Agent (`agents/search_agent.py`)
**Discovers job pages from seed list and job boards**

- **Goal**: Find candidate URLs for job pages
- **Responsibilities**:
  - Load seed list of company career page URLs (400-500 URLs)
  - Generate LinkedIn search URLs with filters
  - Generate Naukri search URLs with filters
  - Return candidate URLs

**Key Methods**:
- `discover_urls()`: Discover URLs from seed list + LinkedIn + Naukri

**Features**:
- ✅ Seed list support (400-500 companies)
- ✅ LinkedIn URL generation with filters
- ✅ Naukri URL generation with filters
- ✅ Configurable job board inclusion

---

### 2.5. Discovery Agent (`agents/discovery_agent.py`) - NEW
**Finds jobs using Google Dorks (Advanced Search Operators)**

- **Goal**: Find ATS job pages directly using Google search operators
- **Responsibilities**:
  - Build Google Dork queries targeting ATS domains
  - Execute Google searches
  - Extract ATS job URLs from results
  - Return candidate URLs

**Key Methods**:
- `discover_jobs()`: Run Google Dorks to find ATS job pages

**Supported ATS Domains**:
- greenhouse.io
- lever.co
- workday.com
- ashbyhq.com
- breezy.hr
- smartrecruiters.com

**Features**:
- ✅ Google Dork query generation
- ✅ ATS domain targeting
- ✅ CAPTCHA detection
- ✅ Rate limiting (5s delay between searches)
- ✅ Limited to 3 queries to avoid bans

**Discovery Modes**:
- `"seed_only"`: Only uses seed list (default)
- `"hybrid"`: Seed list + Google Dorks

---

### 3. Filter Agent (`agents/filter_agent.py`)
**Filters and classifies URLs/pages**

- **Goal**: Filter out irrelevant pages
- **Responsibilities**:
  - Multi-layer URL filtering (Layer 0, 1, 2)
  - Page ownership classification (Layer 3)
  - Job page validation
  - Return only relevant pages

**Key Methods**:
- `filter_urls()`: Filter URLs before visiting
- `validate_page()`: Validate page after visiting

**Filtering Layers**:
- **Layer 0**: URL shape filter (aggregator patterns)
- **Layer 1**: Domain blocklist (job boards)
- **Layer 2**: ATS blocklist (Workday, etc.)
- **Layer 3**: LLM ownership classification

---

### 4. Extract Agent (`agents/extract_agent.py`)
**Extracts jobs from pages**

- **Goal**: Extract job listings from pages
- **Responsibilities**:
  - Intelligent navigation to job listings
  - Extract job information
  - Return structured job data

**Key Methods**:
- `extract_jobs_from_url()`: Extract jobs from URL

**Features**:
- ✅ LLM-based navigation
- ✅ Handles different page layouts
- ✅ Extracts structured job data

---

### 5. Match Agent (`agents/match_agent.py`)
**Matches jobs to resume**

- **Goal**: Score jobs against resume
- **Responsibilities**:
  - Score jobs based on resume match
  - Filter jobs below threshold
  - Return matched jobs with scores

**Key Methods**:
- `match_jobs()`: Match and score jobs

**Features**:
- ✅ LLM-based matching
- ✅ Configurable threshold
- ✅ Returns match scores

---

### 6. Apply Agent (`agents/apply_agent.py`)
**Handles job applications**

- **Goal**: Apply to matched jobs
- **Responsibilities**:
  - Generate application content
  - Fill application forms
  - Handle ATS systems
  - Submit applications

**Key Methods**:
- `apply_to_job()`: Apply to a job
- `cleanup()`: Cleanup resources

**Features**:
- ✅ Playwright automation
- ✅ Human-like behavior
- ✅ ATS handling
- ✅ Duplicate detection

---

### 7. Memory Agent (`agents/memory_agent.py`)
**Logs and maintains knowledge**

- **Goal**: Remember past actions
- **Responsibilities**:
  - Log all applications
  - Track applied jobs
  - Store failed/skipped pages
  - Maintain decision history
  - Provide statistics

**Key Methods**:
- `log_application()`: Log application
- `get_application_count_today()`: Get daily count
- `has_applied_to()`: Check if already applied
- `get_statistics()`: Get memory stats

**Features**:
- ✅ JSON/SQLite logging
- ✅ Decision tracking
- ✅ Knowledge store
- ✅ Statistics

---

## Agentic Loop

The orchestrator runs an autonomous loop:

```python
while not goal_complete:
    # 1. Search Agent - Discover URLs (seed list + LinkedIn + Naukri)
    urls = await search_agent.discover_urls()
    
    # 1.5. Discovery Agent - Hybrid Mode (Google Dorks) - Optional
    if discovery_mode == "hybrid":
        dork_urls = await discovery_agent.discover_jobs(browser_agent)
        urls.extend(dork_urls)
    
    # 2. Filter Agent - Filter URLs (Layer 0, 1, 2)
    filtered_urls = filter_agent.filter_urls(urls)
    
    # 3. Extract Agent - Intelligent navigation & job extraction
    jobs = await extract_agent.extract_jobs_batch(filtered_urls)
    
    # 4. Match Agent - Match jobs to resume (0-1 scale)
    matched_jobs = match_agent.match_jobs(jobs)
    
    # 5. Scoring Agent - Score jobs (0-100 scale)
    for job in matched_jobs:
        score_result = await scoring_agent.score_job(job)
        job["score"] = score_result["score"]
        job["reasoning"] = score_result["reasoning"]
    
    # 6. Memory Agent - Log discovered jobs
    memory_agent.log_application(matched_jobs)
    
    # 7. Excel Exporter - Export to Excel
    excel_exporter.export_jobs_to_excel(matched_jobs)
    
    # Check if goal complete
    if daily_limit_reached or max_iterations_reached:
        break
```

## Benefits of Multi-Agent Architecture

✅ **Autonomous**: Each agent makes decisions independently  
✅ **Modular**: Easy to modify individual agents  
✅ **Scalable**: Can add new agents easily  
✅ **Testable**: Each agent can be tested separately  
✅ **Maintainable**: Clear separation of concerns  
✅ **Adaptive**: Agents can learn and improve  

## Usage

Run the multi-agent system:

```bash
python main.py
```

The system uses a multi-agent architecture with all agents coordinated through the orchestrator.

## Configuration

All agents share the same configuration file (`config.json`):

```json
{
  "job_titles": ["Frontend Developer"],
  "locations": ["Remote", "Bangalore"],
  "resume_path": "./resume.txt",
  "max_applications_per_day": 5,
  "use_seed_list": true,
  "seed_list_path": "./seed_companies.json",
  "models": {
    "page_classifier": "llama3.2:3b",
    "job_extractor": "llama3.2:3b",
    "resume_parser": "llama3.2:3b",
    "cover_letter": "llama3.1:8b"
  }
}
```

## Future Enhancements

1. **Agent Communication**: Direct agent-to-agent messaging
2. **Parallel Processing**: Run agents in parallel
3. **Agent Learning**: Agents learn from past decisions
4. **Agent Specialization**: Specialized agents for specific job boards
5. **Distributed Agents**: Run agents on different machines

