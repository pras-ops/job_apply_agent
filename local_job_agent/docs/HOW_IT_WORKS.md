# How the Local AI Job Auto-Apply Agent Works

## 🎯 The Big Picture

This agent **discovers company career pages from a seed list** and **intelligently navigates** through them using LLM-driven decisions to find and apply to jobs that match your resume. It uses **local AI (Ollama)** for reasoning and **Playwright** for browser automation.

---

## 🔄 The Complete Journey (Step-by-Step)

### **START**: You run `python main.py`

```
┌─────────────────────────────────────────┐
│  1. Load config.json                    │
│     - Job titles: ["Frontend Dev"]     │
│     - Locations: ["Remote", "India"]    │
│     - Resume: "./test_resume.txt"      │
│     - Seed list: "./seed_companies.json"│
└───────────────┬─────────────────────────┘
                │
                ▼
┌─────────────────────────────────────────┐
│  2. Connect to Ollama                   │
│     (Local LLM server at :11434)       │
└───────────────┬─────────────────────────┘
                │
                ▼
┌─────────────────────────────────────────┐
│  3. Parse Resume                        │
│     LLM extracts:                       │
│     - Skills: React, JavaScript          │
│     - Experience: 5 years                │
│     - Education: B.Tech                 │
└───────────────┬─────────────────────────┘
                │
                ▼
┌─────────────────────────────────────────┐
│  4. Initialize Multi-Agent System       │
│     - Search Agent (seed list)          │
│     - Filter Agent (URL filtering)     │
│     - Extract Agent (intelligent nav)    │
│     - Match Agent (resume matching)     │
│     - Apply Agent (form filling)         │
│     - Memory Agent (logging)            │
└───────────────┬─────────────────────────┘
                │
                ▼
┌─────────────────────────────────────────┐
│  5. Start Browser (Playwright)          │
│     Opens Chromium window                │
└───────────────┬─────────────────────────┘
                │
                ▼
        ┌───────┴───────┐
        │  MAIN LOOP    │
        └───────┬───────┘
                │
```

---

## 🔍 PHASE 1: URL Discovery

### Step 1: Load Seed List

**What happens:**
- Loads company career page URLs from `seed_companies.json`
- No search engines used - direct access to known company pages
- Typically 400-500 company URLs loaded

**Example URLs loaded:**
```
https://www.tesla.com/careers
https://www.uber.com/us/en/careers/
https://www.nvidia.com/en-us/about-nvidia/careers/
https://www.salesforce.com/company/careers/
...
```

**Why this works:**
- Faster than search engines (no query delays)
- More reliable (direct access to known pages)
- Focused on company career pages (no job board noise)

---

### Step 1.5: Generate Job Board URLs (Optional)

**What happens:**
- Generates LinkedIn search URLs with filters (job titles, locations, remote, etc.)
- Generates Naukri search URLs with filters
- Only if enabled in config (`include_linkedin`, `include_naukri`)

**Example URLs:**
```
https://www.linkedin.com/jobs/search/?keywords=Frontend%20Developer&location=Bangalore
https://www.naukri.com/frontend-developer-jobs-in-bangalore
```

---

### Step 1.6: Google Dorks Discovery (Hybrid Mode - Optional)

**What happens** (only if `discovery_mode: "hybrid"` in config):
- Uses Google Dorks (advanced search operators) to find ATS job pages
- Targets specific ATS domains: Greenhouse, Lever, Workday, Ashby, Breezy, SmartRecruiters
- Executes Google searches with queries like:
  ```
  site:greenhouse.io OR site:lever.co ("Frontend Developer" OR "Software Engineer") "Remote"
  ```
- Extracts ATS job URLs from search results
- Limited to 3 queries per session to avoid bans
- 5 second delay between searches

**Why this works:**
- Bypasses job boards and aggregators
- Finds jobs directly on ATS platforms
- Discovers jobs not in seed list

**Discovery Modes:**
- `"seed_only"` (default): Seed list + LinkedIn + Naukri
- `"hybrid"`: Seed list + LinkedIn + Naukri + Google Dorks

---

## 🔎 PHASE 2: URL Filtering

### Step 2: Multi-Layer URL Filtering

**Filtering Order (applied before visiting pages):**

1. **Layer 0 - URL Shape Filter**
   ```
   ❌ /jobs? (query parameter)
   ❌ /jobs/ (generic listing)
   ❌ /job-description
   ✅ /careers/frontend-engineer  ← Passes
   ```

2. **Layer 1 - Domain Blocklist**
   ```
   ❌ linkedin.com
   ❌ indeed.com
   ❌ glassdoor.com
   ❌ monster.com
   ❌ naukri.com
   ✅ startupx.io  ← Passes
   ```

3. **Layer 2 - ATS Blocklist**
   ```
   ❌ workday.com
   ❌ greenhouse.io
   ❌ lever.co
   ❌ successfactors.com
   ✅ startupx.io  ← Passes
   ```

**Result:** Only direct company career pages with valid patterns remain.

---

## 🧠 PHASE 3: Intelligent Page Navigation

### Step 3: Step-by-Step LLM-Driven Navigation

**For each URL from seed list:**

#### 3.1: Navigate to URL
- Browser navigates to the career page
- Checks for Access Denied/blocked pages
- Skips if blocked (saves time)

#### 3.2: Extract Complete Page Information
- **Full page content** (up to 5000 chars, not truncated)
- **All links** (up to 100) with parent context
- **All form elements** (up to 30) with labels and context
- **HTML structure** snippets for form analysis

**What's extracted:**
```
Page Content: "We're hiring! Join our team..."
Links: 
  - "View Jobs" → /careers/jobs
  - "Open Positions" → /careers/list
  - "Search Jobs" → /careers/search
Forms:
  - input[name="job_title"] placeholder="Search jobs..."
  - input[name="location"] placeholder="Location..."
  - button[type="submit"] text="Search"
```

#### 3.3: Ask LLM: "What should I do next?"

**LLM analyzes:**
- Full page content
- All available links
- All form elements
- Job titles to find
- Locations to match

**LLM decides one of:**
1. **`click_link`** - Click a link to job listings (provides exact URL)
2. **`fill_search`** - Fill search form with job title + location
3. **`extract_jobs`** - This page has job listings, extract them
4. **`skip`** - Page is not useful

**Example LLM Decision:**
```json
{
  "action": "click_link",
  "target": "https://company.com/careers/jobs",
  "reasoning": "Found 'View Jobs' link that leads to job listings",
  "confidence": 0.90
}
```

#### 3.4: Execute Action

**If `click_link`:**
- Navigates to the link URL
- Waits for page to load
- Repeats from Step 3.2 (up to 10 navigation steps)

**If `fill_search`:**
- LLM identifies form fields (job title, location, search button)
- Fills job title field
- Fills location field
- Clicks search button or presses Enter
- Waits for results
- Repeats from Step 3.2

**If `extract_jobs`:**
- Proceeds to job extraction (Step 4)

**If `skip`:**
- Moves to next URL

#### 3.5: Repeat Until Jobs Found
- Up to 10 navigation steps per URL
- Each step asks LLM for next action
- Continues until job listings found or max steps reached

**Example Navigation Path:**
```
Step 1: https://company.com/careers
  → LLM: "Click 'View Jobs' link"
Step 2: https://company.com/careers/jobs
  → LLM: "Fill search form with 'Frontend Developer' and 'Remote'"
Step 3: https://company.com/careers/jobs?q=Frontend+Developer&loc=Remote
  → LLM: "Extract jobs from this page"
Step 4: Extract jobs...
```

---

## 📄 PHASE 4: Job Extraction & Matching

### Step 4: Extract Jobs from Listing Page

**What happens:**
- If search form was used, LLM finds matching jobs from results
- Otherwise, extracts all jobs from page
- LLM returns structured job data

**LLM Output:**
```json
{
  "matching_jobs": [
    {
      "title": "Frontend Engineer",
      "location": "Remote",
      "url": "https://company.com/careers/frontend",
      "description": "We're looking for..."
    }
  ]
}
```

### Step 5: Match Jobs with Resume

**What happens:**
- For each job, LLM scores match against resume

**LLM Analysis:**
```
Job Requirements:
- React (5 years) ← You have 5 years ✅
- JavaScript (3 years) ← You have 5 years ✅
- Remote location ← You prefer Remote ✅

Match Score: 0.85 (85% match)
Decision: Apply
```

**Only jobs with score >= 0.7 proceed**

---

## ✍️ PHASE 5: Application Generation

### Step 6: Generate Application Content

**What happens:**
- LLM generates tailored content for each job

**Generated Content:**
```json
{
  "cover_letter": "Dear Hiring Manager,\n\nI am excited to apply...",
  "short_bio": "Experienced Frontend Developer with 5 years...",
  "form_answers": {
    "full_name": "John Doe",
    "email": "john@example.com",
    "experience": "5 years",
    "why_hire": "I bring strong React expertise..."
  }
}
```

---

## 🤖 PHASE 6: Auto-Apply

### Step 7: Apply via Browser (with Retry Logic)

**What happens:**
1. Navigate to job URL
2. **Auto-Skip Checks:**
   - Access Denied/blocked? → Skip
   - CAPTCHA detected? → Skip
   - Login required? → Skip
   - External ATS? → Skip
3. Wait for page to fully load
4. Find form fields (with visibility checks)
5. Fill form fields:
   - Job title field → Filled
   - Location field → Filled
   - Name, email, etc. → Filled
6. Upload resume (if file input found)
7. Find and click submit button (multiple selector strategies)
8. **Retry on failure** (up to 2 retries for DOM timing issues)
9. Log result

**Human-Like Behavior:**
- Random delays (1-4 seconds)
- Scrolls before clicking
- Waits for elements to be visible
- JavaScript click fallback
- Retry logic for timing issues

**Example Result:**
```json
{
  "status": "submitted",
  "reason": "Application submitted successfully",
  "timestamp": "2025-01-12T14:30:00"
}
```

---

## 📊 PHASE 7: Logging

### Step 8: Log Application

**What happens:**
- Stores application attempt in `./logs/applications_2025-01-12.json`

**Logged Data:**
```json
{
  "job_title": "Frontend Engineer",
  "company": "StartupX",
  "job_url": "https://startupx.io/careers/frontend",
  "status": "submitted",
  "match_score": 0.85,
  "timestamp": "2025-01-12T14:30:00",
  "application_content": {...}
}
```

**Daily Limit:**
- Counts only "submitted" applications
- Stops when limit reached (default: 2/day)

---

## 🎨 Key Design Features

### 1. **Seed List Only (No Search Engines)**
- Uses curated list of company career pages
- Faster and more reliable than search
- Direct access to known good URLs

### 2. **Step-by-Step LLM Navigation**
- LLM analyzes each page and decides next action
- Intelligent navigation through career pages
- Handles different page structures automatically

### 3. **Complete Page Context**
- LLM sees full page content (not truncated)
- All links with context
- All forms with labels and structure
- Better decision-making

### 4. **Access Denied Detection**
- Detects blocked/denied pages early
- Skips gracefully without errors
- Continues to next URL

### 5. **Retry-Aware Application**
- Retries form submissions on DOM timing errors
- Multiple selector strategies
- Better success rate

### 6. **Comprehensive Logging**
- Detailed timing for each operation
- Progress indicators at every step
- Easy to identify bottlenecks

### 7. **Resume-Aware**
- Only applies to relevant jobs
- Scores each job against resume

### 8. **Safe & Selective**
- Auto-skips CAPTCHA/login/ATS
- Daily limits enforced
- Comprehensive logging

---

## 📈 Performance

**Per Session:**
- Seed URLs: 400-500 loaded
- URLs After Filtering: ~300 (after multi-layer filtering)
- URLs Processed: Up to 20 (one at a time)
- Navigation Steps: Up to 10 per URL
- LLM Calls: ~3-5 per URL (page analysis, form filling, job matching)
- Processing Time: ~30-90 seconds per URL (including navigation)
- Applications: Up to daily limit (default: 2)

**Total Time:**
- ~10-30 minutes for processing 20 URLs
- ~2-5 minutes per application

**Logging:**
- Every operation is timed and logged
- Easy to see where time is spent
- Identifies bottlenecks quickly

---

## 🔧 Configuration

**config.json controls:**
- Job titles to search for
- Locations to target
- Resume path
- Daily application limit
- Ollama models to use
- Personal info (name, email)
- Seed list path (`seed_list_path`)
- Seed list mode (`seed_list_mode: "only"`)

---

## ✅ What It Does Well

1. **Intelligent Navigation** - LLM decides how to navigate through pages
2. **Complete Context** - LLM sees full page content for better decisions
3. **Access Denied Handling** - Gracefully skips blocked pages
4. **Form Filling** - Multiple strategies for reliable form interaction
5. **Retry Logic** - Handles DOM timing issues automatically
6. **Detailed Logging** - See exactly what's happening and how long it takes
7. **Resume-Aware** - Only applies to relevant jobs
8. **Safe Limits** - Daily limits prevent spam

---

## ⚠️ What It Skips

1. **Access Denied Pages** - Detected and skipped early
2. **Login Pages** - Auto-detected and skipped
3. **CAPTCHA Pages** - Auto-detected and skipped
4. **External ATS** - Auto-detected and skipped
5. **Multi-Step Wizards** - Too complex, skipped
6. **Enterprise Sites** - Often blocked, skipped
7. **Job Boards** - Filtered at URL level
8. **Aggregator Pages** - Pattern-based detection removes them

---

## 🚀 Current Status

**Fully Functional:**
- ✅ Seed list loading
- ✅ Multi-layer URL filtering
- ✅ Step-by-step LLM navigation
- ✅ Complete page context extraction
- ✅ Access Denied detection
- ✅ Intelligent form filling
- ✅ Job extraction
- ✅ Resume matching
- ✅ Application generation
- ✅ Browser auto-apply with retry
- ✅ Comprehensive logging

**Ready to use!** Just run `python main.py` and watch it work.

---

## 🎓 How It's Different

**Traditional Tools:**
- ❌ Require known job boards
- ❌ Break on unknown pages
- ❌ Use brittle selectors
- ❌ Blindly spam applications

**This Agent:**
- ✅ Uses seed list (no search engines)
- ✅ Intelligent LLM-driven navigation
- ✅ Understands any page (LLM-based)
- ✅ No selectors needed
- ✅ Applies selectively (resume-aware)
- ✅ Handles blocked pages gracefully
- ✅ Retries on failures

---

## 📝 Example Log Output

```
   [1/20] Processing: https://www.company.com/careers...
      [Step 1/10] Analyzing: https://www.company.com/careers... (elapsed: 0.0s)
         🔄 Extracting page information...
         ⏳ Getting page content...
         ✓ Got page content (15234 chars)
         ⏳ Extracting links...
         ✓ Found 87 links, processing first 100...
         ⏳ Extracting forms/inputs...
         ✓ Found 12 form elements, processing first 30...
         ✓ Page info extracted in 3.2s: 87 links, 12 forms
         🔄 Asking LLM to analyze page and decide next action...
         ⏳ Calling LLM (this may take 10-30 seconds)...
         ✓ LLM responded in 18.5s
         ✓ Parsed LLM response successfully
         → Decision: click_link (confidence: 0.90) - Found 'View Jobs' link
         → Clicking link: https://www.company.com/careers/jobs...
         ✓ Navigated successfully in 4.1s
      [Step 2/10] Analyzing: https://www.company.com/careers/jobs... (elapsed: 25.8s)
         ...
         → Decision: fill_search (confidence: 0.90) - Search form available
         🔍 Filling search form...
         ✓ Filled job title field: input[name='job_title']
         ✓ Filled location field: input[name='location']
         ✓ Clicked search button: button[type='submit']
      [Step 3/10] Analyzing: https://www.company.com/careers/jobs?q=Frontend... (elapsed: 45.2s)
         ...
         → Decision: extract_jobs (confidence: 0.95) - Job listings visible
         ✓ Found job listings page
         🔍 Finding matching jobs from job listing page...
         ⏳ Calling LLM to match jobs (this may take 10-30 seconds)...
         ✓ LLM job matching completed in 22.3s
         ✓ Found 3 matching jobs in 25.1s
      ✓ Extracted 3 job(s) from https://www.company.com/careers in 70.3s
```

This is a **fully autonomous, intelligent agent** that works like a human job seeker, but faster and more systematic.
