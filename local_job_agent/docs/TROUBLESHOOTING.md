# Troubleshooting Guide

This guide helps you diagnose and fix common issues when the agent can't find or apply to jobs.

## Common Issues and Solutions

### 1. Agent Finds "No Jobs" Even When Jobs Exist

**Symptoms:**
- Agent processes URLs but reports "0 jobs found"
- Pages are being skipped or filtered out
- Navigation stops early

**Possible Causes & Fixes:**

#### A. Over-Aggressive URL Filtering

**Problem:** ATS systems (Workday, Greenhouse) or valid career pages are being blocked.

**Solution:**
1. **Disable ATS filtering** in `config.json`:
   ```json
   {
     "filtering": {
       "avoid_ATS_only_sites": false
     }
   }
   ```
2. **Disable job board filtering** (if needed):
   ```json
   {
     "filtering": {
       "avoid_job_boards": false
     }
   }
   ```
3. **Check filtering stats** in logs - look for lines like:
   ```
   Filtering stats: {'blocked_ats': 15, 'blocked_domain': 8, ...}
   ```
   If `blocked_ats` is high, disabling ATS filtering will help.

#### B. Page Load Timeouts

**Problem:** Pages timeout before content loads (especially heavy JS sites like Uber, Tesla).

**Solution:**
1. **Increase timeouts** in `config.json`:
   ```json
   {
     "browser": {
       "timeout": 120000,
       "network_idle_timeout": 60000
     }
   }
   ```
   - `timeout`: Navigation timeout (default: 90000ms = 90s)
   - `network_idle_timeout`: Wait for network idle (default: 30000ms = 30s)

2. **Check logs** for timeout errors:
   ```
   ⚠️  Page timeout: Timeout 30000ms exceeded
   ```
   If you see this, increase `network_idle_timeout`.

#### C. Access Denied / Bot Detection

**Problem:** Pages block automated browsers (403, "Access Denied", Cloudflare).

**Solution:**
1. **Enable stealth mode** (default: enabled):
   ```json
   {
     "browser": {
       "stealth_mode": true
     }
   }
   ```

2. **Use VPN/Proxy** (see `VPN_SETUP.md`):
   ```json
   {
     "vpn": {
       "enabled": true,
       "type": "proton"  // or "residential", "tor"
     }
   }
   ```

3. **Custom User Agent** (if needed):
   ```json
   {
     "browser": {
       "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36..."
     }
   }
   ```

4. **Run in non-headless mode** (already default):
   ```json
   {
     "browser": {
       "headless": false
     }
   }
   ```

#### D. LLM Navigation Logic Issues

**Problem:** LLM misses visible job links or makes wrong decisions.

**Solution:**
1. **Check LLM decision logs** - Look for:
   ```
   → Decision: skip (confidence: 0.30) - Page not useful
   ```
   If confidence is low but page has jobs, the LLM might be too strict.

2. **Verify job titles match site wording**:
   - If config has "Frontend Developer" but site uses "Software Engineer", update config:
     ```json
     {
       "job_titles": ["Frontend Developer", "Software Engineer", "Frontend Engineer"]
     }
     ```

3. **Check page content extraction**:
   - Look for: `✓ Got page content (15234 chars)`
   - If content is very short (< 500 chars), page might not be loading fully
   - Increase `network_idle_timeout` or add manual delay

4. **Review navigation steps**:
   - Logs show each step: `[Step 1/10] Analyzing: ...`
   - If it stops early, check what decision was made
   - LLM might be choosing "skip" when it should "click_link"

### 2. Configuration Issues

**Symptoms:**
- Agent fails to start
- Missing files or models
- Wrong paths

**Solution:**
1. **Run with validation** - The agent now validates config on startup:
   ```
   ⚠️  No job_titles specified in config
   ⚠️  Resume file not found: ./resume.pdf
   ```

2. **Check required fields**:
   ```json
   {
     "job_titles": ["Frontend Developer"],
     "locations": ["Remote", "India"],
     "resume_path": "./test_resume.txt",
     "models": {
       "page_classifier": "llama3.2:3b",
       "job_extractor": "llama3.2:3b"
     }
   }
   ```

3. **Verify Ollama models**:
   ```bash
   ollama list
   ```
   Ensure required models are installed:
   - `llama3.2:3b` (for classification, extraction)
   - `llama3.1:8b` (for cover letters, optional)

### 3. Page-Specific Issues

#### Tesla / Uber / Salesforce Pages

**Problem:** These sites often block automated browsers or have complex loading.

**Solution:**
1. **Disable enterprise filtering** (if needed):
   ```json
   {
     "filtering": {
       "avoid_enterprise_sites": false
     }
   }
   ```

2. **Increase timeouts** (see above)

3. **Check Access Denied detection**:
   - Agent automatically skips blocked pages
   - Look for: `⏭ Skipping page (blocked/denied): ...`
   - If page is valid but blocked, try VPN/proxy

#### Workday / Greenhouse ATS Pages

**Problem:** ATS systems are complex and often require login.

**Solution:**
1. **Disable ATS filtering** (see above)

2. **Note:** Even with filtering disabled, ATS pages may still require:
   - Manual login
   - CAPTCHA solving
   - Multi-step wizards

   The agent will skip these automatically if detected.

### 4. Performance Issues

**Symptoms:**
- Very slow processing (> 2 minutes per URL)
- LLM calls taking too long

**Solution:**
1. **Reduce max navigation steps** (in `extract_agent.py`):
   ```python
   max_navigation_steps=5  # Default is 10
   ```

2. **Limit URLs processed** (in `orchestrator.py`):
   ```python
   max_pages = 10  # Process fewer URLs per session
   ```

3. **Use faster models** (if available):
   ```json
   {
     "models": {
       "page_classifier": "llama3.2:1b",  // Smaller, faster
       "job_extractor": "llama3.2:1b"
     }
   }
   ```

### 5. Debugging Tips

#### Enable Detailed Logging

The agent logs extensively. Look for:

1. **Filtering stats**:
   ```
   Filtering stats: {'blocked_ats': 5, 'blocked_domain': 12, ...}
   ```

2. **Navigation decisions**:
   ```
   → Decision: click_link (confidence: 0.90) - Found 'View Jobs' link
   ```

3. **Page content**:
   ```
   ✓ Got page content (15234 chars)
   ```

4. **LLM timing**:
   ```
   ✓ LLM responded in 18.5s
   ```

#### Watch Browser (Non-Headless Mode)

With `headless: false`, you can watch what the agent does:
- See if pages load correctly
- Check if forms are found
- Verify navigation steps

#### Check Logs Directory

Application logs are saved to `./logs/`:
- `applications_YYYY-MM-DD.json` - All application attempts
- `applications.db` - SQLite database (if enabled)

Review these to see:
- Which URLs were processed
- Which jobs were found
- Why applications were skipped

### 6. Step-by-Step Debugging

If agent finds "no jobs":

1. **Check filtering**:
   - Look at filtering stats
   - Temporarily disable filters (`avoid_ATS_only_sites: false`)
   - Re-run and compare results

2. **Check timeouts**:
   - Look for timeout errors in logs
   - Increase `timeout` and `network_idle_timeout`
   - Re-run and see if more pages load

3. **Check navigation**:
   - Review LLM decisions in logs
   - If LLM keeps choosing "skip", check page content extraction
   - Verify job titles match site wording

4. **Check blocked pages**:
   - Look for "Access Denied" or "blocked/denied" messages
   - Try VPN/proxy if many pages are blocked
   - Check if specific sites always fail (might need manual handling)

5. **Verify config**:
   - Run with config validation (automatic)
   - Check all required fields are present
   - Verify resume file exists

### 7. Getting Help

If issues persist:

1. **Check logs** - Look for error patterns
2. **Review filtering stats** - See what's being blocked
3. **Test with single URL** - Manually test problematic URLs
4. **Compare with reference projects** - See how similar projects handle issues

## Quick Fix Checklist

- [ ] ATS filtering disabled (`avoid_ATS_only_sites: false`)
- [ ] Timeouts increased (`timeout: 120000`, `network_idle_timeout: 60000`)
- [ ] Stealth mode enabled (`stealth_mode: true`)
- [ ] Job titles match site wording
- [ ] Resume file exists and is readable
- [ ] Ollama models installed (`ollama list`)
- [ ] Config validated (check startup warnings)
- [ ] VPN/proxy configured (if pages are blocked)
- [ ] Logs reviewed for patterns

## Example: Fixing "No Jobs Found"

**Problem:** Agent processes 20 URLs but finds 0 jobs.

**Steps:**

1. **Check filtering stats**:
   ```
   Filtering stats: {'blocked_ats': 12, 'blocked_domain': 3, ...}
   ```
   → 12 ATS pages blocked! Disable ATS filtering.

2. **Update config**:
   ```json
   {
     "filtering": {
       "avoid_ATS_only_sites": false
     }
   }
   ```

3. **Re-run** - Should now process ATS pages.

4. **If still 0 jobs**, check navigation logs:
   ```
   → Decision: skip (confidence: 0.20) - Page not useful
   ```
   → LLM is too strict. Check page content extraction.

5. **Increase timeouts** and re-run.

6. **If specific sites fail**, check for "Access Denied" messages and try VPN.

---

**Remember:** The agent is designed to be conservative (skip uncertain pages). If you need to process more pages, temporarily disable filters and increase timeouts.

