# LLM-Based Intelligent Navigation

## Overview

The agent now uses **LLM to intelligently navigate** through pages to find job listings. Instead of hard-coded link patterns, the LLM analyzes each page and decides the best action to take.

## How It Works

### 1. Page Analysis
When a page loads, the LLM:
- Analyzes page content
- Identifies links on the page
- Detects search forms
- Understands page structure

### 2. Action Decision
The LLM decides one of 4 actions:

#### Action 1: `click_link`
**When**: LLM finds a link that leads to job listings
- Example: "View Jobs", "Browse Openings", "/careers/list"
- **Action**: Click the link and navigate
- **Target**: URL of the link to click

#### Action 2: `fill_search`
**When**: LLM finds a search form on the page
- Example: Job search box, filter form
- **Action**: Fill search form with job titles/locations and submit
- **Target**: Search query to use

#### Action 3: `extract_jobs`
**When**: Current page already contains job listings
- **Action**: Extract jobs from this page
- **Target**: None (already on job listings page)

#### Action 4: `skip`
**When**: Page is not useful
- **Action**: Skip this page and move to next
- **Target**: None

### 3. Navigation Flow

```
1. Load career page
   ↓
2. LLM analyzes page
   ↓
3. LLM decides action:
   - click_link → Navigate to link
   - fill_search → Fill and submit search
   - extract_jobs → Extract jobs
   - skip → Move to next page
   ↓
4. Execute action
   ↓
5. If navigated, repeat from step 2 (max 3 steps)
   ↓
6. Extract jobs from final page
```

## Example Scenarios

### Scenario 1: Career Page with Job Listing Link
```
Page: https://company.com/careers/
LLM sees: Link "View All Jobs" → /careers/list/
Decision: click_link → /careers/list/
Action: Click link
Result: Navigate to job listings page
```

### Scenario 2: Career Page with Search Form
```
Page: https://company.com/careers/
LLM sees: Search form for jobs
Decision: fill_search → "Frontend Developer Bangalore"
Action: Fill form, submit
Result: Navigate to search results page
```

### Scenario 3: Direct Job Listings Page
```
Page: https://company.com/careers/list/
LLM sees: Job listings already visible
Decision: extract_jobs
Action: Extract jobs from current page
Result: Jobs extracted
```

## Navigation Limits

- **Max Steps**: 3 navigation steps per page
- **Prevents**: Infinite loops, getting stuck
- **Fallback**: If navigation fails, check current page for keywords

## Decision Logging

All navigation decisions are logged:
- **Type**: `navigation_action`
- **Input**: Page content, links found, forms found
- **Output**: LLM decision (action, target, reasoning)
- **Context**: Navigation step, confidence, URL

## Benefits

✅ **Intelligent**: LLM understands page context  
✅ **Flexible**: Handles different page layouts  
✅ **Search Support**: Can use search forms on job sites  
✅ **Adaptive**: Learns from navigation patterns  
✅ **Tracked**: All decisions logged for analysis  

## Configuration

No configuration needed - works automatically. Navigation depth is limited to 3 steps to prevent loops.

## Troubleshooting

### Issue: LLM keeps clicking wrong links
**Solution**: Check decision logs to see what LLM is seeing. Adjust prompts if needed.

### Issue: Navigation takes too long
**Solution**: Reduce `max_navigation_steps` in code (currently 3).

### Issue: Search forms not being filled
**Solution**: Check if search input is detected. LLM may need better form detection.

## Future Improvements

1. **Pattern Learning**: Analyze logged decisions to create navigation rules
2. **Multi-step Search**: Handle complex search forms with filters
3. **Breadcrumb Navigation**: Use breadcrumbs to navigate back if needed
4. **Page Type Detection**: Better detection of page types (career page, listing page, etc.)

