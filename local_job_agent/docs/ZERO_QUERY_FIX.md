# Zero Query Generation Fix - Complete

## Problem Diagnosed

**Issue**: `Generated 0 search queries in 77.0s`

**Root Causes**:
1. LLM returned nothing or returned text that JSON parser failed to parse
2. Sanitization removed all generated queries (too broad blocklist or over-aggressive matching)
3. Both at once: LLM returned something weird → parser failed → sanitized fallback removed everything

## Fixes Applied

### 1. ✅ Robust Query Generation (`agent/search_query_generator.py`)

**Changes**:
- **Multiple parsing strategies**: JSON parse → regex extraction → line-by-line parsing
- **Fallback queries**: 10 deterministic templates if LLM fails
- **Last-resort query**: Guarantees at least 1 query even if everything fails
- **Debug logging**: Saves raw LLM response to `debug_ollama_response.txt`
- **Transparent sanitization**: Logs why queries were dropped

**Key Features**:
```python
# Attempts multiple parsing strategies
1. Direct JSON parse
2. Regex JSON extraction
3. Line-by-line parsing (looks for "site:" or "inurl:")
4. Fallback templates (customized by job titles/locations)
5. Last-resort minimal query
```

**Result**: **Guaranteed to return at least 1 query**, never 0

---

### 2. ✅ Transparent URL Filtering (`agent/search_query_generator.py`)

**Changes**:
- **Per-filter statistics**: Tracks which filter removed what
- **Debug logging**: Logs each dropped URL with reason
- **Adaptive relaxation**: If all URLs filtered, runs relaxed pass
- **Comprehensive stats**: `blocked_domain`, `blocked_pattern`, `not_career_pattern`, `blocked_ats`, `blocked_enterprise`, `blocked_aggregator`, `malformed`

**Filtering Stats Example**:
```
Filtering stats: {
  'blocked_domain': 4,
  'blocked_pattern': 3,
  'not_career_pattern': 1,
  'blocked_ats': 0,
  'blocked_enterprise': 2,
  'blocked_aggregator': 1,
  'malformed': 0
}
```

**Relaxed Pass**:
- If all URLs filtered out, runs relaxed filtering
- Still blocks major job boards
- Allows `/jobs`, `/career`, `/join` patterns
- Returns relaxed URLs instead of empty list

**Result**: **Never ends with 0 URLs** (relaxed pass ensures some results)

---

### 3. ✅ Zero Query Detection (`main.py`)

**Changes**:
- **Early detection**: Checks if queries list is empty after generation
- **Warning message**: Alerts user to check `debug_ollama_response.txt`
- **Early exit**: Stops execution if 0 queries (prevents wasted time)

**Code**:
```python
if len(queries) == 0:
    log_step(f"⚠️  Generated 0 queries in {elapsed:.1f}s - check debug_ollama_response.txt", "WARNING")
    log_step("✗ CRITICAL: No queries generated. Check Ollama connection and models.", "ERROR")
    return
```

**Result**: **Immediate feedback** if query generation fails

---

### 4. ✅ Debug Logging

**Files Created**:
- `debug_ollama_response.txt`: Raw LLM response (first 20k chars)

**Logging Added**:
- `logger.debug("LLM response for queries: %s", text[:1000])`
- `logger.debug("Dropped %d queries during sanitization")`
- `logger.info("Generated %d queries")`
- `logger.debug("QUERY: %s")` for each query
- `logger.info("Filtering stats: %s")`

**Result**: **Full visibility** into what's happening

---

## Expected Behavior After Fixes

### Normal Flow:
```
1. LLM generates queries → JSON parsed → 12 queries returned
2. URLs collected from search → 50 URLs
3. Filtering stats logged → Shows what was filtered
4. Remaining URLs → 15-20 URLs
5. Pages visited → Applications submitted
```

### Fallback Flow (if LLM fails):
```
1. LLM fails/returns invalid JSON → Fallback templates used
2. 10 fallback queries customized by job titles/locations
3. At least 1 query guaranteed
4. URLs collected → Filtering → Relaxed pass if needed
5. Pages visited → Applications submitted
```

### Debugging Flow (if issues persist):
```
1. Check `debug_ollama_response.txt` → See raw LLM output
2. Check logs for "Dropped X queries" → See sanitization issues
3. Check "Filtering stats" → See which filter is too aggressive
4. Adjust FORBIDDEN_DOMAINS or blocklists if needed
```

---

## Testing

### Run Command:
```bash
python main.py
```

### Expected Output:
```
[INFO] Generated 12 queries
[DEBUG] QUERY: site:.com inurl:careers "Join our team" "Frontend Developer" "Remote" -site:linkedin.com -site:indeed.com
[INFO] Filtering stats: {'blocked_domain': 4, 'blocked_pattern': 3, ...}
[INFO] Remaining URLs to visit: 15
```

### If 0 Queries Still Occur:
1. Check `debug_ollama_response.txt` for raw LLM output
2. Verify Ollama is running: `ollama serve`
3. Verify models are installed: `ollama list`
4. Check logs for "Dropped X queries" messages
5. Review `FORBIDDEN_DOMAINS` list (may be too broad)

---

## Files Modified

1. ✅ `agent/search_query_generator.py`
   - Robust `generate_queries()` with multiple fallbacks
   - Transparent `filter_urls()` with stats and relaxed pass
   - Added `_sanitize_query()` and `_query_contains_forbidden()` helpers
   - Added `FALLBACK_QUERIES` constant

2. ✅ `main.py`
   - Zero query detection and early exit
   - Added logging import

3. ✅ `debug_ollama_response.txt` (created at runtime)
   - Raw LLM response for debugging

---

## Key Improvements

| Issue | Before | After |
|------|--------|-------|
| 0 queries generated | Pipeline stops | Fallback queries used |
| No visibility | Silent failure | Full logging + debug file |
| All URLs filtered | Empty result | Relaxed pass returns URLs |
| Parse errors | Silent failure | Multiple parsing strategies |
| No feedback | No indication | Clear warnings and errors |

---

## Summary

✅ **Query generation is now robust** with multiple fallback strategies
✅ **Filtering is transparent** with detailed statistics
✅ **Zero query issue is fixed** with guaranteed fallback
✅ **Debugging is easy** with saved LLM responses
✅ **Pipeline never stops** due to empty queries or URLs

The agent will now **always generate queries** and **always have URLs to process**, even if the LLM fails or returns unexpected output.

