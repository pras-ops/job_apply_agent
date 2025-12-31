# Database Query Utilities

## Overview

These utilities allow you to query the SQLite database **in real-time** while `main.py` is running. Jobs are logged immediately when discovered, so you can monitor progress live.

## Files Created

1. **`query_db.py`** - Full-featured query utility with multiple options
2. **`quick_query.py`** - Simple quick check script
3. **`monitor.py`** - Real-time monitoring with auto-refresh

## Usage

### 1. Quick Query (Simple)

```bash
python quick_query.py
```

Shows:
- Latest 10 jobs
- Total jobs count
- Jobs discovered today

### 2. Full Query Utility

```bash
# Show statistics and latest jobs (default)
python query_db.py

# Show only statistics
python query_db.py --stats

# Show latest 20 jobs
python query_db.py --latest 20

# Show jobs with score >= 80
python query_db.py --score 80

# Show jobs from LinkedIn
python query_db.py --source linkedin

# Search for jobs
python query_db.py --search "AI Engineer"
```

### 3. Real-Time Monitoring

**Option A: Watch Mode (Auto-refresh)**
```bash
python query_db.py --watch

# Custom refresh interval (default: 5 seconds)
python query_db.py --watch --interval 3
```

**Option B: Simple Monitor**
```bash
python monitor.py
```

## Example Output

### Statistics
```
============================================================
📊 REAL-TIME STATISTICS
============================================================
Total Jobs: 24
Jobs Today: 24
Recent (5 min): 3

By Status:
  discovered: 24

By Source:
  career_page: 15
  linkedin: 6
  naukri: 3

Score Statistics:
  Average: 72.5
  Range: 45 - 95
  Scored Jobs: 24

Top Companies:
  Google: 4 jobs
  Microsoft: 3 jobs
  Amazon: 2 jobs
============================================================
```

### Latest Jobs
```
============================================================
📋 LATEST JOBS (10 jobs)
============================================================

[1] AI Engineer
    Company: Google
    Location: Bangalore
    Source: career_page
    Score: 85
    Time: 2025-01-15T14:30:45
    Reasoning: Strong match with AI and automation skills...

[2] Automation Engineer
    Company: Microsoft
    Location: Remote
    Source: linkedin
    Score: 78
    Time: 2025-01-15T14:28:12
...
```

## Workflow

### Terminal 1: Run Main Application
```bash
python main.py
```

### Terminal 2: Monitor Progress
```bash
# Option 1: Simple monitor
python monitor.py

# Option 2: Full watch mode
python query_db.py --watch
```

### Terminal 3: Quick Queries (Optional)
```bash
# Check stats
python query_db.py --stats

# Find high-scoring jobs
python query_db.py --score 80

# Search for specific jobs
python query_db.py --search "Google"
```

## Database Schema

The database stores:
- **Basic Info**: job_title, company, job_url, location, source
- **Scoring**: match_score (0-1), score (0-100), reasoning
- **Details**: description, requirements, skills, experience, salary
- **Timestamps**: timestamp, discovered_date, posted_date
- **Status**: discovered, submitted, skipped, failed

## SQL Queries (Direct)

You can also query directly using SQLite:

```bash
# Windows PowerShell
sqlite3 .\logs\applications.db "SELECT COUNT(*) FROM applications;"

# Show all jobs
sqlite3 .\logs\applications.db "SELECT job_title, company, score FROM applications ORDER BY score DESC LIMIT 10;"

# Get statistics
sqlite3 .\logs\applications.db "SELECT source, COUNT(*) FROM applications GROUP BY source;"
```

## Tips

1. **Run in separate terminal** - Don't interrupt main.py
2. **Watch mode** - Best for real-time monitoring
3. **Quick query** - Use for quick checks
4. **Database is updated immediately** - No need to wait for completion
5. **SQLite is thread-safe** - Safe to query while writing

## Troubleshooting

### Database not found
```
⚠️  Database not found: ./logs/applications.db
```
**Solution**: Run `main.py` first to create the database

### No jobs found
```
Total jobs in database: 0
```
**Solution**: 
- Wait for main.py to discover jobs
- Check if SQLite logging is enabled in config.json
- Verify `"format": "sqlite"` in config.json

### Permission errors
**Solution**: Make sure the database file is not locked by another process

