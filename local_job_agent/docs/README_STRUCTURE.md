# Project Structure Guide

## 📁 Directory Overview

This project follows a clean, organized structure:

### Root Directory
Contains only essential entry points and configuration:
- `main.py` - Main application entry point
- `setup_wizard.py` - Interactive setup wizard
- `config.json` - Main configuration
- `README.md` - Main documentation
- `requirements.txt` - Dependencies

### Key Directories

| Directory | Purpose | Contains |
|-----------|---------|----------|
| `agent/` | Core components | Browser, LLM client, resume parser, session manager |
| `agents/` | Orchestration agents | Discovery, extract, match, apply, orchestrator |
| `scripts/` | Utility scripts | Query, analysis, export, setup, utils |
| `docs/` | Documentation | All markdown documentation files |
| `config/` | Configuration | Questions template, user config |
| `data/` | Data files | Resumes, seed lists, exported data |
| `tests/` | Tests | All test files |
| `logs/` | Logs | Database, log files, cookies |
| `exports/` | Exports | Generated Excel/CSV files |
| `legacy/` | Legacy code | Old implementations (reference) |

## 🚀 Quick Reference

### Running Main Application
```bash
python main.py
```

### Running Setup Wizard
```bash
python setup_wizard.py
```

### Running Scripts
```bash
# Query database
python scripts/query/query_db.py

# Analyze data
python scripts/analysis/analyze_data_issues.py

# Export jobs
python scripts/export/export_matched_jobs_csv.py

# Setup tools
python scripts/setup/setup_models.py

# Utilities
python scripts/utils/monitor.py
```

## 📚 Documentation

All documentation is in `docs/`:
- `docs/ORGANIZATION.md` - Complete organization guide
- `docs/FINAL_STRUCTURE.md` - Final structure documentation
- `docs/QUICK_START.md` - Quick start guide
- `docs/ARCHITECTURE.md` - Architecture documentation

## ✅ Organization Status

**Complete** - All files are properly organized!

See `docs/ORGANIZATION.md` for detailed information.

