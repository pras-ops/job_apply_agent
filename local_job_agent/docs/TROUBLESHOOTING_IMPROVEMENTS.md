# Troubleshooting Improvements Applied

## Summary

Based on comprehensive analysis of common issues (filtering, timeouts, bot detection, LLM navigation), the following improvements have been implemented to make the agent more robust and easier to troubleshoot.

---

## 1. ✅ Configurable ATS/Job Board Filtering

**Problem:** Over-aggressive filtering was blocking valid career pages (especially Workday/Greenhouse ATS systems).

**Solution:**
- Added `filtering` section to `config.json.example`:
  ```json
  {
    "filtering": {
      "avoid_ATS_only_sites": false,  // Allow Workday/Greenhouse
      "avoid_job_boards": true,         // Still block LinkedIn/Indeed
      "avoid_enterprise_sites": true    // Block large enterprises
    }
  }
  ```
- Updated `SearchQueryGenerator` to respect these settings
- Filtering is now configurable per session

**Files Changed:**
- `config.json.example` - Added filtering section
- `agent/search_query_generator.py` - Made filtering configurable
- `agents/filter_agent.py` - Passes config to query generator

**Usage:**
- Set `avoid_ATS_only_sites: false` to process Workday/Greenhouse pages
- Set `avoid_job_boards: false` to allow LinkedIn/Indeed (not recommended)
- Check filtering stats in logs to see what's being blocked

---

## 2. ✅ Configurable Timeouts

**Problem:** Default 30s timeout was too short for slow/heavy pages (Uber, Tesla, Salesforce).

**Solution:**
- Added `timeout` and `network_idle_timeout` to browser config
- Defaults: `timeout: 90000` (90s), `network_idle_timeout: 30000` (30s)
- Both are configurable per session

**Files Changed:**
- `config.json.example` - Added timeout settings
- `agent/browser_agent_async.py` - Uses configurable timeouts
- `agents/filter_agent.py` - Passes timeout config to browser

**Usage:**
```json
{
  "browser": {
    "timeout": 120000,           // 2 minutes for navigation
    "network_idle_timeout": 60000  // 1 minute for network idle
  }
}
```

---

## 3. ✅ Enhanced Stealth Mode

**Problem:** Some sites block automated browsers (Cloudflare, 403 errors).

**Solution:**
- Added `stealth_mode` flag (default: `true`)
- Enhanced anti-detection features:
  - More realistic user agent
  - Navigator.webdriver removal
  - Plugin/language spoofing
  - Chrome runtime object
- Configurable user agent

**Files Changed:**
- `config.json.example` - Added stealth settings
- `agent/browser_agent_async.py` - Enhanced stealth scripts

**Usage:**
```json
{
  "browser": {
    "stealth_mode": true,
    "user_agent": null  // Use default, or set custom
  }
}
```

---

## 4. ✅ Configuration Validation

**Problem:** Missing or invalid config caused silent failures.

**Solution:**
- Added `validate_config()` function in `main_agentic.py`
- Checks required fields (job_titles, locations, resume_path)
- Validates file existence
- Warns about low timeouts
- Informs about disabled filters

**Files Changed:**
- `main_agentic.py` - Added validation function

**Output Example:**
```
📋 Configuration Warnings:
   ⚠️  Browser timeout is less than 60s - may cause timeouts on slow pages
   ℹ️  ATS filtering is DISABLED - Workday/Greenhouse pages will be processed
```

---

## 5. ✅ Enhanced LLM Navigation Prompts

**Problem:** LLM was too strict, skipping valid pages with jobs.

**Solution:**
- Updated navigation prompt to be more inclusive
- Added guidance: "Be INCLUSIVE: If you see ANY job-related content, prefer extract_jobs or click_link over skip"
- Added note: "Even if page uses ATS (Workday, Greenhouse), still try to navigate if jobs are visible"
- More examples of job listing links

**Files Changed:**
- `agents/extract_agent.py` - Enhanced `_llm_decide_next_action` prompt

**Impact:**
- LLM now more likely to find jobs on ATS pages
- Better recognition of job listing links
- Less false "skip" decisions

---

## 6. ✅ Comprehensive Troubleshooting Guide

**Problem:** No centralized guide for debugging issues.

**Solution:**
- Created `TROUBLESHOOTING.md` with:
  - Common issues and solutions
  - Step-by-step debugging
  - Configuration examples
  - Quick fix checklist
  - Example scenarios

**Files Created:**
- `TROUBLESHOOTING.md` - Complete troubleshooting guide

---

## 7. ✅ Better Error Handling & Logging

**Problem:** Errors were unclear, making debugging difficult.

**Solution:**
- Enhanced error messages with context
- Better timeout handling (graceful fallback)
- More detailed navigation step logging
- Filtering stats logged clearly

**Files Changed:**
- `agent/browser_agent_async.py` - Better timeout handling
- `agent/search_query_generator.py` - Detailed filtering stats
- `agents/extract_agent.py` - Enhanced step logging

---

## Quick Reference: Common Fixes

### Fix "No Jobs Found"

1. **Disable ATS filtering:**
   ```json
   {
     "filtering": {
       "avoid_ATS_only_sites": false
     }
   }
   ```

2. **Increase timeouts:**
   ```json
   {
     "browser": {
       "timeout": 120000,
       "network_idle_timeout": 60000
     }
   }
   ```

3. **Enable stealth mode:**
   ```json
   {
     "browser": {
       "stealth_mode": true
     }
   }
   ```

### Fix "Access Denied" Pages

1. **Use VPN/Proxy** (see `VPN_SETUP.md`)

2. **Custom user agent:**
   ```json
   {
     "browser": {
       "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)..."
     }
   }
   ```

3. **Run non-headless:**
   ```json
   {
     "browser": {
       "headless": false
     }
   }
   ```

### Fix Timeout Errors

1. **Increase timeouts** (see above)

2. **Check network idle timeout:**
   ```json
   {
     "browser": {
       "network_idle_timeout": 60000
     }
   }
   ```

3. **Check logs** for specific timeout errors

---

## Testing the Improvements

### Test 1: ATS Pages (Workday/Greenhouse)

**Before:**
- ATS pages blocked by default
- 0 jobs found on Workday sites

**After:**
- Set `avoid_ATS_only_sites: false`
- ATS pages processed
- Jobs extracted from Workday/Greenhouse

### Test 2: Slow Pages (Uber/Tesla)

**Before:**
- Timeout errors on heavy JS pages
- Pages skipped due to timeout

**After:**
- Increased `timeout: 120000`
- Pages load successfully
- Jobs extracted

### Test 3: Blocked Pages (Cloudflare)

**Before:**
- "Access Denied" errors
- Pages skipped immediately

**After:**
- Stealth mode enabled
- Better anti-detection
- More pages accessible

---

## Configuration Template

Use this template for troubleshooting:

```json
{
  "job_titles": ["Frontend Developer", "Software Engineer"],
  "locations": ["Remote", "India"],
  "resume_path": "./test_resume.txt",
  "max_applications_per_day": 2,
  "browser": {
    "headless": false,
    "slow_mo": 100,
    "timeout": 120000,
    "network_idle_timeout": 60000,
    "stealth_mode": true,
    "user_agent": null
  },
  "filtering": {
    "avoid_ATS_only_sites": false,
    "avoid_job_boards": true,
    "avoid_enterprise_sites": false
  },
  "models": {
    "page_classifier": "llama3.2:3b",
    "job_extractor": "llama3.2:3b",
    "resume_parser": "llama3.2:3b",
    "cover_letter": "llama3.1:8b"
  }
}
```

---

## Next Steps

1. **Test with your seed list** - Run with ATS filtering disabled
2. **Monitor logs** - Check filtering stats and navigation decisions
3. **Adjust timeouts** - If pages still timeout, increase further
4. **Review TROUBLESHOOTING.md** - For detailed debugging steps

---

## Files Modified

- ✅ `config.json.example` - Added filtering and timeout settings
- ✅ `agent/search_query_generator.py` - Configurable filtering
- ✅ `agent/browser_agent_async.py` - Configurable timeouts and stealth
- ✅ `agents/filter_agent.py` - Passes config to components
- ✅ `agents/extract_agent.py` - Enhanced LLM prompts
- ✅ `main_agentic.py` - Configuration validation
- ✅ `main.py` - Updated SearchQueryGenerator initialization
- ✅ `TROUBLESHOOTING.md` - Complete troubleshooting guide
- ✅ `TROUBLESHOOTING_IMPROVEMENTS.md` - This document

---

All improvements are backward compatible. Existing configs will work with sensible defaults.

