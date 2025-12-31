# LinkedIn, Naukri & Excel Export Implementation

## Overview

The agent now supports:
1. **LinkedIn job discovery** - Generates LinkedIn search URLs
2. **Naukri job discovery** - Generates Naukri search URLs  
3. **Excel export** - Exports all discovered jobs to Excel with full details

## Features Added

### 1. ✅ LinkedIn Support

**Implementation:**
- `JobBoardSearcher.generate_linkedin_urls()` method
- Generates LinkedIn job search URLs with filters:
  - Job titles
  - Locations
  - Date posted (Past week, Past month, etc.)
  - Experience level (Internship, Entry, Mid-Senior, etc.)
  - Job type (Full-time, Part-time, Contract, etc.)
  - Remote filter
  - Easy Apply filter

**Example URLs Generated:**
```
https://www.linkedin.com/jobs/search/?keywords=Frontend%20Developer&location=Bangalore&f_TPR=r604800&f_AL=true
https://www.linkedin.com/jobs/search/?keywords=Software%20Engineer&location=Remote&f_WT=2&f_AL=true
```

**Based on:** `Auto_job_applier_linkedIn` and `EasyApplyJobsBot` patterns

### 2. ✅ Naukri Support

**Implementation:**
- `JobBoardSearcher.generate_naukri_urls()` method
- Generates Naukri search URLs with:
  - Job titles
  - Locations
  - Experience range
  - Salary range (optional)
- Both API-style and direct search URLs

**Example URLs Generated:**
```
https://www.naukri.com/jobapi/v3/search?keyword=Frontend%20Developer&location=Bangalore&experience=0-5
https://www.naukri.com/frontend-developer-jobs-in-bangalore
```

### 3. ✅ Excel Export

**Implementation:**
- `ExcelExporter` class with two methods:
  - `export_jobs_to_excel()` - Main export method (uses pandas)
  - `_export_with_openpyxl()` - Fallback method (uses openpyxl directly)

**Excel Columns:**
1. Job Title
2. Company
3. Location
4. Job URL (clickable link)
5. Match Score
6. Description (first 500 chars)
7. Requirements
8. Skills (comma-separated)
9. Experience
10. Salary
11. Job Type
12. Posted Date
13. Source (career_page, linkedin, naukri)
14. Discovered Date
15. Status (discovered)

**Features:**
- Auto-adjusted column widths
- Frozen header row
- Bold headers
- Clickable job URLs
- Timestamped filenames: `jobs_YYYY-MM-DD_HH-MM-SS.xlsx`
- Saved to `./exports/` directory

### 4. ✅ Source Tracking

**Implementation:**
- Jobs are tagged with source:
  - `"career_page"` - From company career pages
  - `"linkedin"` - From LinkedIn search
  - `"naukri"` - From Naukri search

**Usage:**
- Helps identify where jobs were found
- Useful for filtering/analysis in Excel

## Configuration

### Enable/Disable Job Boards

In `config.json`:
```json
{
  "filtering": {
    "include_linkedin": true,
    "include_naukri": true
  }
}
```

### Export Directory

In `config.json`:
```json
{
  "export_dir": "./exports"
}
```

## Workflow

### Before:
```
Seed List → Filter → Extract → Match → Log (JSON only)
```

### After:
```
Seed List + LinkedIn URLs + Naukri URLs
  ↓
Filter (job boards now allowed)
  ↓
Extract Jobs
  ↓
Match Jobs
  ↓
Log to JSON + Export to Excel
```

## Excel File Structure

**File Location:** `./exports/jobs_YYYY-MM-DD_HH-MM-SS.xlsx`

**Sheet Name:** "Discovered Jobs"

**Sample Row:**
| Job Title | Company | Location | Job URL | Match Score | ... |
|-----------|---------|----------|---------|-------------|-----|
| Frontend Developer | TechCorp | Bangalore | https://... | 0.85 | ... |

## Dependencies

**New Requirements:**
- `pandas>=2.0.0` - For DataFrame and Excel export
- `openpyxl>=3.1.0` - Excel file format support

**Install:**
```bash
pip install pandas openpyxl
```

## Usage

### Run Agent

```bash
python main.py
```

### Output

1. **Console:** Shows discovered jobs with source
2. **JSON Log:** `./logs/applications_YYYY-MM-DD.json`
3. **Excel File:** `./exports/jobs_YYYY-MM-DD_HH-MM-SS.xlsx`

### Example Console Output

```
🔍 [Search Agent] Discovering job pages...
   ✓ Using 479 URLs from seed list
   🔗 Generating LinkedIn and Naukri search URLs...
      ✓ Generated 8 LinkedIn search URLs
      ✓ Generated 8 Naukri search URLs
   ✓ Discovered 495 candidate URLs

📋 [Memory Agent] Logging discovered jobs...
   ✓ Found: Frontend Developer at TechCorp (score: 0.85, source: linkedin)
   ✓ Found: Software Engineer at StartupX (score: 0.78, source: career_page)
   ✓ Found: React Developer at CompanyY (score: 0.82, source: naukri)

📊 [Excel Exporter] Exporting jobs to Excel...
   ✓ Jobs exported to: ./exports/jobs_2025-01-15_14-30-45.xlsx
```

## Benefits

1. **More Job Sources:** LinkedIn and Naukri add hundreds of job listings
2. **Easy Analysis:** Excel format for filtering, sorting, analysis
3. **Complete Details:** All job information in one place
4. **Clickable Links:** Direct access to job postings
5. **Source Tracking:** Know where each job came from

## Notes

- **No Application:** Jobs are only discovered, not applied to
- **LinkedIn/Naukri:** May require login for some pages (handled by browser agent)
- **Excel Size:** Large job lists may create large Excel files
- **Format:** Excel files use `.xlsx` format (compatible with Excel, Google Sheets, LibreOffice)

