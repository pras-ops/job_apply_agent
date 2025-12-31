# Quick Start Guide

## How to Run the Agent

### 1. Prerequisites Check

```powershell
# Check Python version (need 3.10+)
python --version

# Check if Ollama is running
# Start Ollama from Start Menu or run: ollama serve

# Check if models are downloaded
C:\Users\admin\AppData\Local\Programs\Ollama\ollama.exe list
```

### 2. Install Dependencies

```powershell
cd local_job_agent
pip install -r requirements.txt
playwright install chromium
```

### 3. Download Models

```powershell
python setup_models.py
```

Or manually:
```powershell
C:\Users\admin\AppData\Local\Programs\Ollama\ollama.exe pull deepseek-r1:1.5b
C:\Users\admin\AppData\Local\Programs\Ollama\ollama.exe pull llama3.2:3b
C:\Users\admin\AppData\Local\Programs\Ollama\ollama.exe pull llama3.1:8b
```

### 4. Configure

Edit `config.json`:
- Set your `resume_path`
- Set `job_titles` and `locations`
- Set `personal_info` (name, email)

### 5. Run

```powershell
python main.py
```

## Common Issues & Fixes

### Issue: "Ollama not found"
**Fix:** The script automatically finds Ollama. If it doesn't, add Ollama to PATH or use full path.

### Issue: "JSON parse failed"
**Fix:** This is now fixed - using `invoke_json` for better parsing.

### Issue: "LLM taking too long"
**Fix:** Prompts are now optimized. If still slow, check Ollama is running properly.

### Issue: "Page blocked/denied"
**Fix:** This is expected for some sites (Tesla, Uber). The agent skips them automatically.

### Issue: "No jobs found"
**Fix:** 
- Check seed list has valid URLs
- Try disabling ATS filtering: `"avoid_ATS_only_sites": false`
- Increase timeouts in browser config

## What to Expect

1. **Startup** (30-90 seconds):
   - Loads config
   - Parses resume
   - Initializes agents

2. **Discovery** (1-5 minutes):
   - Loads seed list (479 URLs)
   - Filters URLs (removes job boards/ATS)
   - Processes remaining URLs

3. **Navigation** (30-120 seconds per URL):
   - LLM analyzes page
   - Decides next action
   - Navigates to job listings

4. **Extraction** (10-30 seconds per page):
   - Extracts job listings
   - Matches to resume
   - Prepares applications

5. **Application** (2-5 minutes per job):
   - Generates cover letter
   - Fills application form
   - Submits application

## Performance Tips

- **Faster processing**: Reduce `max_pages` in orchestrator (default: 20)
- **More jobs**: Increase `max_pages` or disable ATS filtering
- **Better accuracy**: Use larger models (llama3.1:8b for navigation)
- **Fewer blocks**: Enable VPN/proxy in config

## Monitoring Progress

Watch the console output:
- `✓` = Success
- `⚠️` = Warning (continues)
- `✗` = Error (skips and continues)

Check logs:
- `./logs/applications_YYYY-MM-DD.json` - Application attempts
- `./logs/llm_decisions/` - LLM decision logs

