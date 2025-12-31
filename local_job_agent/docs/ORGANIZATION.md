# Project Organization

## Directory Structure

```
local_job_agent/
│
├── agent/                          # Core agent components (lower-level utilities)
│   ├── __init__.py
│   ├── ollama_client.py            # LLM client wrapper
│   ├── browser_agent_async.py      # Browser automation
│   ├── resume_parser.py            # Resume parsing
│   ├── session_manager.py          # Cookie/session management
│   ├── question_answering.py       # Question answering system
│   ├── resume_generator.py         # Resume generation/tailoring
│   ├── job_matcher.py              # Job matching logic
│   ├── job_extractor.py            # Job extraction
│   ├── job_deduplicator.py         # Duplicate detection
│   ├── logger.py                   # Logging system
│   └── ... (other core utilities)
│
├── agents/                         # High-level orchestration agents
│   ├── __init__.py
│   ├── orchestrator.py             # Main orchestrator (coordinates all agents)
│   ├── discovery_agent.py          # Company/job discovery
│   ├── extract_agent.py            # Job extraction agent
│   ├── match_agent.py              # Job matching agent
│   ├── apply_agent.py              # Application agent
│   ├── filter_agent.py             # URL filtering agent
│   ├── search_agent.py             # Search agent
│   ├── scoring_agent.py            # Job scoring agent
│   ├── memory_agent.py             # Memory/logging agent
│   ├── data_validator.py           # Data validation
│   ├── extraction_validator.py     # Extraction validation
│   ├── excel_exporter.py           # Excel export
│   └── ... (other high-level agents)
│
├── scripts/                        # Utility scripts
│   ├── __init__.py
│   │
│   ├── query/                      # Database query scripts
│   │   ├── __init__.py
│   │   ├── query_db.py             # Full database query utility
│   │   ├── query_matched_jobs.py   # Query matched jobs
│   │   ├── quick_query.py          # Quick query script
│   │   └── show_matched_jobs_summary.py  # Summary display
│   │
│   ├── analysis/                   # Analysis scripts
│   │   ├── __init__.py
│   │   └── analyze_data_issues.py  # Data quality analysis
│   │
│   ├── export/                     # Export scripts
│   │   ├── __init__.py
│   │   ├── export_matched_jobs_csv.py  # Export to CSV
│   │   └── get_all_matched_jobs_details.py  # Export full details
│   │
│   ├── setup/                      # Setup/configuration scripts
│   │   ├── __init__.py
│   │   ├── setup_models.py         # Setup Ollama models
│   │   ├── setup_ollama_models.py  # Alternative setup
│   │   ├── update_config.py        # Update configuration
│   │   ├── refine_config.py        # Refine configuration
│   │   └── persistence_config.py   # Persistence configuration
│   │
│   └── utils/                      # Utility scripts
│       ├── __init__.py
│       ├── clear_logs.py           # Clear log files
│       ├── monitor.py              # Monitor database
│       └── unlimited_discovery.py  # Unlimited discovery mode
│
├── config/                         # Configuration files
│   ├── questions.yaml.example      # Questions template
│   └── questions.yaml              # User's questions (created by setup wizard)
│
├── docs/                           # All documentation
│   ├── README.md                   # Main documentation (if separate from root)
│   ├── ARCHITECTURE.md             # Architecture documentation
│   ├── QUICK_START.md              # Quick start guide
│   ├── ORGANIZATION.md             # This file
│   └── ... (all other .md files)
│
├── tests/                          # Test files
│   ├── test_setup.py               # Setup tests
│   ├── test_dry_run.py             # Dry run tests
│   ├── quick_test.py               # Quick tests
│   ├── test_validator.py           # Validator tests
│   └── ... (other test files)
│
├── legacy/                         # Legacy code (kept for reference)
│   └── ... (old implementations)
│
├── exports/                        # Job exports (Excel, CSV)
│   └── ... (generated export files)
│
├── logs/                           # Application logs and database
│   ├── applications.db             # SQLite database
│   ├── cookies/                    # Saved cookies
│   └── ... (log files)
│
├── data/                           # Data files
│   ├── resume.txt                  # Resume file
│   ├── test_resume.txt             # Test resume
│   ├── seed_companies.json         # Seed company list
│   ├── matched_jobs_complete.csv   # Exported CSV
│   ├── matched_jobs_full_details.txt  # Exported details
│   └── ... (other data files)
│
├── main.py                         # Main entry point ⭐
├── setup_wizard.py                 # Setup wizard ⭐
├── config.json                     # Main configuration file ⭐
├── config.json.example             # Configuration template
├── requirements.txt                # Python dependencies
├── README.md                       # Main README ⭐
├── LICENSE                         # License file
└── CONTRIBUTING.md                 # Contributing guidelines
```

## Key Directories

### `agent/` - Core Components
Lower-level utilities and core functionality:
- Browser automation
- LLM client
- Resume parsing
- Session management
- Job matching/extraction utilities

### `agents/` - Orchestration Agents
High-level agents that coordinate workflows:
- Orchestrator (main coordinator)
- Discovery, Extract, Match, Apply agents
- Data validation and export

### `scripts/` - Utility Scripts
Organized by function:
- **query/** - Database query utilities
- **analysis/** - Data analysis tools
- **export/** - Export utilities
- **setup/** - Configuration and setup
- **utils/** - General utilities

### `docs/` - Documentation
All markdown documentation files

### `data/` - Data Files
Resumes, seed lists, and exported data files

### `tests/` - Tests
All test files

## Running Scripts

Since scripts are now in subdirectories, run them from the project root:

```bash
# Query scripts
python scripts/query/query_db.py
python scripts/query/quick_query.py
python scripts/query/show_matched_jobs_summary.py

# Analysis scripts
python scripts/analysis/analyze_data_issues.py

# Export scripts
python scripts/export/export_matched_jobs_csv.py
python scripts/export/get_all_matched_jobs_details.py

# Setup scripts
python scripts/setup/setup_models.py
python scripts/setup/update_config.py

# Utility scripts
python scripts/utils/clear_logs.py
python scripts/utils/monitor.py
```

## Main Entry Points

These stay in the root directory:

```bash
# Main application
python main.py

# Setup wizard
python setup_wizard.py
```

## Configuration

Main configuration is in `config.json` (root directory).

Questions database is in `config/questions.yaml` (created by setup wizard).

## File Path Updates

After reorganization, some paths have changed:

- Resume: `./resume.txt` → `./data/resume.txt`
- Queries: `./query_db.py` → `./scripts/query/query_db.py`
- Exports: Files moved to `data/` directory

## Import Paths

Scripts in `scripts/` automatically add parent directories to Python path, so imports work correctly.

## Adding New Files

- **Core utilities** → `agent/`
- **High-level agents** → `agents/`
- **Query tools** → `scripts/query/`
- **Analysis tools** → `scripts/analysis/`
- **Export tools** → `scripts/export/`
- **Setup tools** → `scripts/setup/`
- **Utilities** → `scripts/utils/`
- **Documentation** → `docs/`
- **Tests** → `tests/`
- **Data files** → `data/`

