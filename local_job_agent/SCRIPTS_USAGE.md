# Utility Scripts Usage Guide

## 📍 Important: Run from Project Root

**Always run scripts from the `local_job_agent/` directory (project root):**

```bash
# ✅ Correct
cd local_job_agent
python scripts/utils/unlimited_discovery.py

# ❌ Wrong (will fail)
cd testjob
python scripts/utils/unlimited_discovery.py
```

## 🗂️ Available Scripts

### Query Scripts (`scripts/query/`)

Query and analyze the job database:

```bash
# Full database query utility
python scripts/query/query_db.py

# Quick query (latest 10 jobs)
python scripts/query/quick_query.py

# Show matched jobs summary
python scripts/query/show_matched_jobs_summary.py

# Query matched jobs with filters
python scripts/query/query_matched_jobs.py
```

### Analysis Scripts (`scripts/analysis/`)

Analyze data quality and issues:

```bash
# Analyze data quality issues in database
python scripts/analysis/analyze_data_issues.py
```

### Export Scripts (`scripts/export/`)

Export job data to various formats:

```bash
# Export matched jobs to CSV
python scripts/export/export_matched_jobs_csv.py

# Get all matched jobs with full details
python scripts/export/get_all_matched_jobs_details.py
```

### Setup Scripts (`scripts/setup/`)

Configuration and setup utilities:

```bash
# Setup Ollama models
python scripts/setup/setup_models.py
python scripts/setup/setup_ollama_models.py

# Update configuration
python scripts/setup/update_config.py

# Refine configuration
python scripts/setup/refine_config.py

# Persistence configuration
python scripts/setup/persistence_config.py
```

### Utility Scripts (`scripts/utils/`)

General utilities:

```bash
# Enable unlimited discovery mode (no daily limits)
python scripts/utils/unlimited_discovery.py

# Monitor database in real-time
python scripts/utils/monitor.py

# Clear log files
python scripts/utils/clear_logs.py
```

## 🎯 Common Use Cases

### Enable Unlimited Discovery

To remove daily application limits and accept all jobs:

```bash
cd local_job_agent
python scripts/utils/unlimited_discovery.py
```

This sets:
- `max_applications_per_day`: 9999
- `min_match_score`: 0.0
- `discovery_mode`: "hybrid"

### Query Database

Check how many jobs have been discovered:

```bash
cd local_job_agent
python scripts/query/quick_query.py
```

### Export Jobs

Export all matched jobs to CSV:

```bash
cd local_job_agent
python scripts/export/export_matched_jobs_csv.py
```

### Analyze Data Quality

Check for data quality issues:

```bash
cd local_job_agent
python scripts/analysis/analyze_data_issues.py
```

## 🔧 Troubleshooting

### "No such file or directory" Error

**Problem:** Script can't find `config.json` or other files.

**Solution:** Make sure you're in the project root:
```bash
cd local_job_agent  # Navigate to project root first
python scripts/utils/unlimited_discovery.py
```

### Import Errors

**Problem:** Module import errors when running scripts.

**Solution:** Scripts automatically add parent directories to Python path. If issues persist, ensure you're running from project root.

## 📝 Notes

- All scripts are designed to be run from the project root (`local_job_agent/`)
- Scripts automatically handle path resolution
- Configuration files are read from the project root
- Output files are saved to appropriate directories (`data/`, `exports/`, `logs/`)

