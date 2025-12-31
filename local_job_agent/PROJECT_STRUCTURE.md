# Project Structure

```
local_job_agent/
├── agent/                    # Core agent components (lower-level)
│   ├── __init__.py
│   ├── ollama_client.py      # LLM client wrapper
│   ├── browser_agent_async.py # Browser automation
│   ├── resume_parser.py      # Resume parsing
│   ├── session_manager.py    # Cookie/session management
│   ├── question_answering.py # Question answering system
│   ├── resume_generator.py   # Resume generation/tailoring
│   ├── job_matcher.py        # Job matching logic
│   ├── job_extractor.py      # Job extraction
│   └── ... (other core agents)
│
├── agents/                   # High-level orchestration agents
│   ├── __init__.py
│   ├── orchestrator.py       # Main orchestrator
│   ├── discovery_agent.py    # Discovery agent
│   ├── extract_agent.py      # Extraction agent
│   ├── match_agent.py        # Matching agent
│   ├── apply_agent.py        # Application agent
│   ├── data_validator.py     # Data validation
│   ├── extraction_validator.py # Extraction validation
│   └── ... (other agents)
│
├── config/                   # Configuration files
│   ├── questions.yaml.example
│   └── (user creates questions.yaml here)
│
├── docs/                     # All documentation
│   ├── README.md (if needed)
│   ├── ARCHITECTURE.md
│   ├── QUICK_START.md
│   └── ... (all .md files)
│
├── scripts/                  # Utility scripts
│   ├── query/
│   │   ├── query_db.py
│   │   ├── query_matched_jobs.py
│   │   ├── quick_query.py
│   │   └── show_matched_jobs_summary.py
│   ├── analysis/
│   │   └── analyze_data_issues.py
│   ├── export/
│   │   ├── export_matched_jobs_csv.py
│   │   └── get_all_matched_jobs_details.py
│   ├── setup/
│   │   ├── setup_models.py
│   │   ├── setup_ollama_models.py
│   │   ├── update_config.py
│   │   └── refine_config.py
│   └── utils/
│       ├── clear_logs.py
│       ├── monitor.py
│       └── unlimited_discovery.py
│
├── tests/                    # Test files
│   ├── test_setup.py
│   ├── test_dry_run.py
│   ├── quick_test.py
│   └── ...
│
├── legacy/                   # Legacy code (keep for reference)
│   └── ...
│
├── exports/                  # Job exports (Excel, CSV)
│   └── ...
│
├── logs/                     # Application logs and database
│   ├── applications.db
│   └── ...
│
├── data/                     # Data files (resumes, seed lists, temp files)
│   ├── resume.txt
│   ├── test_resume.txt
│   ├── seed_companies.json
│   └── (matched jobs CSV/TXT files)
│
├── main.py                   # Main entry point
├── setup_wizard.py           # Setup wizard (main entry point)
├── config.json               # Main configuration file
├── config.json.example       # Configuration template
├── requirements.txt          # Python dependencies
├── README.md                 # Main README
├── LICENSE                   # License file
└── CONTRIBUTING.md           # Contributing guidelines
```

