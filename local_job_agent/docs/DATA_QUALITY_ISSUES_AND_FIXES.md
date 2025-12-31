# Data Quality Issues Analysis & Fixes

## Critical Issues Found

### 1. Empty Company Names (96.6% of jobs)
- **Issue**: 197 out of 204 jobs have empty company fields
- **Impact**: Cannot identify which company the job is from
- **Root Cause**: 
  - LLM extraction sometimes doesn't extract company names
  - Default value is empty string when company field is missing
  - Company name not extracted from URL/domain when missing

### 2. Missing Descriptions (86.3% of jobs)
- **Issue**: 176 out of 204 jobs have no description
- **Impact**: Poor job matching and scoring
- **Root Cause**: LLM extraction truncates content to 3000 chars, may miss descriptions

### 3. Invalid URLs (16 unique cases)
- **Issue**: URLs contain non-URL values:
  - "Oracle Cloud Infrastructure" (company name)
  - "Oracle NetSuite" (company name)
  - Resume PDF paths: "/resumes/AI/Engineering/ai-engineer-resume.pdf"
  - Other non-URL strings
- **Impact**: Cannot access job postings, breaks deduplication
- **Root Cause**: LLM sometimes extracts company names or other text as URLs

### 4. Location Stored in Company Field
- **Issue**: Some locations are being stored as company names (e.g., "INDORE, Madhya Pradesh, India")
- **Root Cause**: LLM extraction confusion between fields

### 5. Duplicate Jobs
- **Issue**: Same job URLs appearing multiple times
- **Impact**: Inflated job counts, wasted processing
- **Root Cause**: Database has UNIQUE constraint on job_url but may be using different URLs for same job

### 6. Match Score Distribution Issues
- **Issue**: Many jobs have same match scores (0.200, 0.400, 0.850)
- **Impact**: Poor differentiation between jobs
- **Root Cause**: Match scoring may not be granular enough

---

## Recommended Fixes

### Fix 1: Extract Company Name from URL/Page
When company name is missing, extract it from:
1. URL domain (e.g., aws.amazon.com → "Amazon Web Services")
2. Page metadata (title, h1, etc.)
3. Career page context

**Location**: `agents/extract_agent.py`, `agent/logger.py`

### Fix 2: Validate and Fix URLs
Before storing, validate URLs:
- Must start with http:// or https://
- If not a valid URL, construct from domain + job path
- If company name in URL field, move to company field

**Location**: `agents/extract_agent.py`, `agents/orchestrator.py`

### Fix 3: Improve LLM Extraction Prompts
- Be more explicit about required fields
- Add examples of correct JSON structure
- Request company name extraction even if not obvious
- Increase content preview size for better context

**Location**: `agents/extract_agent.py` (lines 874-881, 57-73)

### Fix 4: Post-Processing Validation
Add validation layer before logging:
- Ensure all required fields are present
- Validate URL format
- Extract company from URL if missing
- Clean and normalize data

**Location**: Create new `agents/data_validator.py`

### Fix 5: Extract Company from Domain
Create mapping/common domains to company names:
- aws.amazon.com → Amazon Web Services
- microsoft.com → Microsoft
- etc.

**Location**: New utility function

### Fix 6: Better Description Extraction
- Increase content preview size
- Extract descriptions separately if needed
- Use structured extractors where possible

---

## Implementation Priority

1. **High Priority**: Fix 1 (Company name from URL) - Critical for usability
2. **High Priority**: Fix 2 (URL validation) - Prevents data corruption
3. **Medium Priority**: Fix 4 (Post-processing validation) - Prevents future issues
4. **Medium Priority**: Fix 3 (Better prompts) - Improves extraction quality
5. **Low Priority**: Fix 5 (Domain mapping) - Nice to have
6. **Low Priority**: Fix 6 (Description extraction) - Improves matching but not critical

