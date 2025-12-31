# Discovery-Only Mode (No Applications)

## Overview

The agent now operates in **discovery-only mode**: it finds and logs matching jobs but does NOT apply to them.

## Changes Made

### 1. ✅ Progressive Scrolling (DOM-Stable)

**Implementation:**
- `_scroll_page_fully()` now uses progressive scrolling
- Scrolls until DOM height stabilizes (2 consecutive stable checks)
- Reveals lazy-loaded buttons and content
- Mimics human scrolling behavior

**Code:**
```python
previous_height = 0
repeat_stable = 0
while repeat_stable < 2:
    height = await page.evaluate("document.body.scrollHeight")
    if height == previous_height:
        repeat_stable += 1
    else:
        repeat_stable = 0
    await page.mouse.wheel(0, 2000)
    await asyncio.sleep(1.2)
```

### 2. ✅ Fuzzy Button Matching (Large Label List)

**Implementation:**
- `_try_click_job_button()` uses 25+ job navigation labels
- Uses `get_by_text()` for fuzzy matching (not exact)
- Tries button, link, and text-based selectors
- Works for any button wording

**Labels:**
- "view all", "open roles", "openings", "positions"
- "join our team", "jobs at", "career opportunities"
- "explore roles", "search careers", "work with us"
- "we are hiring", "current openings", "job openings"
- "apply now", "submit resume", "engineering jobs"
- And 10+ more variations

### 3. ✅ Auto-Detect & Fill Search Forms

**Implementation:**
- `_auto_fill_search_form()` detects search inputs automatically
- Fills job title and location without asking LLM
- Submits search automatically (Enter key or button click)
- Works for any search form structure

**Selectors:**
- `input[type='search']`
- `input[name*='job']`, `input[id*='job']`
- `input[name*='location']`, `input[id*='location']`
- `input[placeholder*='job']`, `input[placeholder*='location']`

### 4. ✅ Auto-Apply Filters

**Implementation:**
- `_apply_filters()` detects dropdowns/selects
- Identifies location/region/remote filters by name/id
- Selects first non-empty option automatically
- Applies multiple filters if present

**Filter Detection:**
- Keywords: "city", "location", "region", "remote", "workplace", "country", "state"
- Automatically selects first valid option

### 5. ✅ Content Load Validation

**Implementation:**
- Checks if page content is fully loaded (not skeleton)
- Minimum 1000 characters required
- Re-extracts if content too short
- Prevents extraction from incomplete pages

### 6. ✅ Null Safety for Cleanup

**Implementation:**
- Added null checks before cleanup operations
- Prevents `'NoneType' object has no attribute 'cleanup'` errors
- Graceful error handling for all cleanup steps

**Code:**
```python
if self.page is not None:
    await self.page.close()
if self.context is not None:
    await self.context.close()
if self.browser is not None:
    await self.browser.close()
if self.playwright is not None:
    await self.playwright.stop()
```

### 7. ✅ Discovery-Only Mode

**Implementation:**
- Orchestrator skips application step
- Logs jobs as "discovered" (not "submitted")
- Still matches jobs against resume
- Still logs to memory agent

**Status Values:**
- `"discovered"` - Job found and matched
- `"submitted"` - NOT USED (application disabled)

## Flow

### Before (With Application):
```
Extract Jobs → Match → Apply → Log
```

### After (Discovery Only):
```
Extract Jobs → Match → Log (as "discovered")
```

## Expected Behavior

1. **Load career page** → Progressive scroll → Reveal hidden buttons
2. **Click job section** → Fuzzy match any button text
3. **OR detect search form** → Auto-fill job title + location → Submit
4. **OR apply filters** → Auto-select location/remote options
5. **Extract jobs** → Only if content fully loaded (≥1000 chars)
6. **Match jobs** → Score against resume
7. **Log jobs** → Status: "discovered" (NOT "submitted")
8. **Move to next** → No application, just discovery

## Output

Jobs are logged with:
- Status: `"discovered"`
- Match score: `0.0-1.0`
- Job URL: Full link to job posting
- Company: Company name
- Title: Job title
- Location: Job location
- Timestamp: When discovered

## Benefits

- ✅ No accidental applications
- ✅ Faster processing (no form filling/submission)
- ✅ Can review jobs before applying manually
- ✅ Still uses all navigation improvements
- ✅ Handles any career page structure

## Testing

Run the agent and verify:
- [ ] Jobs are discovered and logged
- [ ] Status is "discovered" (not "submitted")
- [ ] No application forms are filled
- [ ] Progressive scrolling works
- [ ] Fuzzy button matching works
- [ ] Search forms auto-filled
- [ ] Filters auto-applied
- [ ] No cleanup crashes

