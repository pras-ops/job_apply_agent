# LLM Decision Tracking System

## Overview

The agent now uses **LLM-based decision making** instead of hard-coded rules for key decisions. All LLM decisions are logged for later analysis, allowing you to extract patterns and create better hard-coded rules.

## Why LLM-Based Decisions?

✅ **More Flexible**: LLM can understand context and nuances  
✅ **Better Accuracy**: Can handle edge cases hard-coded rules miss  
✅ **Learning**: Track decisions to identify patterns  
✅ **Future Optimization**: Use logged data to create better hard-coded rules  

## Decisions Tracked

### 1. Keyword Matching (`keyword_match`)
**What it does**: Determines if page content is relevant to job titles/locations

**LLM Input**:
- Page content preview (2000 chars)
- Job titles to search for
- Locations to search for

**LLM Output**:
```json
{
  "is_relevant": true/false,
  "confidence": 0.0-1.0,
  "reasoning": "explanation",
  "found_keywords": ["Frontend Developer", "Bangalore"]
}
```

**Decision**: Proceed if `is_relevant == true` AND `confidence >= 0.6`

**Logged Data**:
- Input: job titles, locations, content preview
- Output: LLM response
- Final decision: True/False
- Context: URL, confidence

---

### 2. Job Listing Link Detection (`job_listing_link`)
**What it does**: Identifies which links on a career page lead to job listings

**LLM Input**:
- Base URL
- List of links found on page (up to 30)
- Link text and URLs

**LLM Output**:
```json
{
  "job_listing_urls": ["https://company.com/careers/list/", ...],
  "reasoning": "explanation"
}
```

**Decision**: Navigate to URLs in `job_listing_urls` list

**Logged Data**:
- Input: base URL, links found
- Output: LLM response
- Final decision: List of URLs
- Context: count of URLs found

---

## Log Files

### Daily Logs
**Location**: `./logs/llm_decisions/decisions_YYYYMMDD.jsonl`

**Format**: JSONL (one JSON object per line)
```json
{
  "timestamp": "2025-01-12T14:30:00",
  "decision_type": "keyword_match",
  "input": {...},
  "llm_output": {...},
  "final_decision": true,
  "context": {...}
}
```

### Analysis Export
**Location**: `./logs/llm_decisions/analysis_export_YYYYMMDD_HHMMSS.json`

**Format**: Complete export with statistics
```json
{
  "export_date": "2025-01-12T14:30:00",
  "total_decisions": 150,
  "statistics": {
    "total": 150,
    "true_count": 85,
    "false_count": 65,
    "true_percentage": 56.67,
    "patterns": {...}
  },
  "decisions": [...]
}
```

## Analyzing Decisions

### Get Statistics
```python
from agent.llm_decision_tracker import LLMDecisionTracker

tracker = LLMDecisionTracker()
stats = tracker.get_statistics("keyword_match")
print(f"Total: {stats['total']}")
print(f"True: {stats['true_count']} ({stats['true_percentage']}%)")
print(f"False: {stats['false_count']}")
```

### Export for Analysis
```python
export_file = tracker.export_for_analysis()
print(f"Exported to: {export_file}")
```

### Analyze Patterns
1. **Open export file**: `./logs/llm_decisions/analysis_export_*.json`
2. **Look for patterns**:
   - What keywords consistently trigger `is_relevant: true`?
   - What link patterns lead to job listings?
   - What confidence thresholds work best?
3. **Create hard-coded rules** based on patterns

## Example Analysis

### Pattern: Keyword Matching
After analyzing 1000 decisions:
- **Pattern Found**: Pages with "Frontend Developer" + "Bangalore" → 95% relevant
- **Hard-coded Rule**: If both keywords found → skip LLM, proceed directly

### Pattern: Job Listing Links
After analyzing 500 decisions:
- **Pattern Found**: Links with `/careers/list/` → 98% are job listings
- **Hard-coded Rule**: If URL contains `/careers/list/` → use directly, skip LLM

## Switching Back to Hard-Coded

Once you've analyzed enough decisions, you can:

1. **Extract patterns** from logged decisions
2. **Create hard-coded rules** based on patterns
3. **Update code** to use hard-coded rules first, LLM as fallback
4. **Test** and compare accuracy

## Configuration

No configuration needed - tracking is automatic. Logs are saved to:
- `./logs/llm_decisions/` directory

## Benefits

✅ **Data-Driven**: Make decisions based on actual patterns  
✅ **Continuous Improvement**: Learn from every decision  
✅ **Flexible**: Can switch between LLM and hard-coded easily  
✅ **Transparent**: Full visibility into decision-making process  

## Next Steps

1. **Run the agent** and collect decisions
2. **Analyze logs** after 100-1000 decisions
3. **Extract patterns** and create hard-coded rules
4. **Implement hybrid approach**: Hard-coded first, LLM fallback
5. **Measure improvement** in speed and accuracy

