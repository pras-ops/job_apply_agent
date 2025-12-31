"""
Main orchestrator - REFACTORED VERSION
This replaces the old flow with the new specification
"""
import json
import os
import sys
import time
import logging
from typing import Dict, Any, List
from pathlib import Path
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

from agent.ollama_client import OllamaClient
from agent.search_query_generator import SearchQueryGenerator
from agent.page_ownership_classifier import PageOwnershipClassifier
from agent.job_page_validator import JobPageValidator
from agent.job_extractor import JobExtractor
from agent.resume_parser import ResumeParser
from agent.job_matcher import JobMatcher
from agent.application_generator import ApplicationGenerator
from agent.browser_agent import BrowserAgent
from agent.logger import ApplicationLogger
from agent.job_deduplicator import JobDeduplicator
from agent.llm_decision_tracker import LLMDecisionTracker
from agent.llm_navigator import LLMNavigator


def log_step(message: str, level: str = "INFO"):
    """Log a step with timestamp"""
    timestamp = datetime.now().strftime("%H:%M:%S")
    prefix = {
        "INFO": "ℹ️",
        "SUCCESS": "✓",
        "ERROR": "✗",
        "WARNING": "⚠️",
        "PROGRESS": "🔄"
    }.get(level, "•")
    print(f"[{timestamp}] {prefix} {message}")
    sys.stdout.flush()


class JobApplicationAgent:
    """
    Main orchestrator - REFACTORED to match specification
    """
    
    def __init__(self, config_path: str = "config.json"):
        """Initialize the agent"""
        log_step("Starting agent initialization...", "PROGRESS")
        
        log_step(f"Loading configuration from {config_path}...", "PROGRESS")
        self.config = self._load_config(config_path)
        log_step("Configuration loaded successfully", "SUCCESS")
        
        log_step("Initializing Ollama client...", "PROGRESS")
        self.ollama_client = OllamaClient(
            base_url=self.config.get("ollama_base_url", "http://localhost:11434")
        )
        log_step("Ollama client initialized", "SUCCESS")
        
        # Initialize components
        models = self.config.get("models", {})
        
        log_step("Initializing search query generator...", "PROGRESS")
        self.search_query_generator = SearchQueryGenerator(
            self.ollama_client,
            models.get("page_classifier", "llama3.2:3b"),
            self.config
        )
            self.ollama_client,
            model=models.get("page_classifier", "llama3.2:3b")
        )
        log_step("Search query generator initialized", "SUCCESS")
        
        log_step("Initializing page ownership classifier...", "PROGRESS")
        self.page_ownership_classifier = PageOwnershipClassifier(
            self.ollama_client,
            model=models.get("page_classifier", "llama3.2:3b")
        )
        log_step("Page ownership classifier initialized", "SUCCESS")
        
        log_step("Initializing job page validator...", "PROGRESS")
        self.job_page_validator = JobPageValidator(
            self.ollama_client,
            model=models.get("page_classifier", "llama3.2:3b")
        )
        log_step("Job page validator initialized", "SUCCESS")
        
        log_step("Initializing job extractor...", "PROGRESS")
        self.job_extractor = JobExtractor(
            self.ollama_client,
            model=models.get("job_extractor", "llama3.2:3b")
        )
        log_step("Job extractor initialized", "SUCCESS")
        
        log_step("Initializing job deduplicator...", "PROGRESS")
        self.job_deduplicator = JobDeduplicator()
        log_step("Job deduplicator initialized", "SUCCESS")
        
        # Parse resume
        resume_path = self.config.get("resume_path")
        if not resume_path or not os.path.exists(resume_path):
            raise FileNotFoundError(f"Resume not found: {resume_path}")
        
        log_step(f"Parsing resume from {resume_path}...", "PROGRESS")
        log_step("This may take 15-30 seconds...", "INFO")
        resume_parser = ResumeParser(
            self.ollama_client,
            model=models.get("resume_parser", "llama3.2:3b")
        )
        start_time = time.time()
        self.resume_data = resume_parser.parse(resume_path)
        elapsed = time.time() - start_time
        log_step(f"Resume parsed in {elapsed:.1f}s: {len(self.resume_data.get('skills', []))} skills found", "SUCCESS")
        
        log_step("Initializing job matcher...", "PROGRESS")
        self.job_matcher = JobMatcher(
            self.ollama_client,
            self.resume_data,
            min_match_score=self.config.get("min_match_score", 0.7)
        )
        log_step("Job matcher initialized", "SUCCESS")
        
        # Personal info
        self.personal_info = {
            "name": self.config.get("personal_info", {}).get("name", "Your Name"),
            "email": self.config.get("personal_info", {}).get("email", "your.email@example.com")
        }
        
        log_step("Initializing application generator...", "PROGRESS")
        self.application_generator = ApplicationGenerator(
            self.ollama_client,
            self.resume_data,
            self.personal_info,
            model=models.get("cover_letter", "llama3.1:8b")
        )
        log_step("Application generator initialized", "SUCCESS")
        
        # Browser agent
        log_step("Initializing browser agent...", "PROGRESS")
        browser_config = self.config.get("browser", {})
        vpn_config = self.config.get("vpn", {})
        self.browser_agent = BrowserAgent(
            headless=browser_config.get("headless", False),
            slow_mo=browser_config.get("slow_mo", 100),
            timeout=browser_config.get("timeout", 90000),
            vpn_config=vpn_config
        )
        log_step("Browser agent initialized", "SUCCESS")
        
        # Logger
        log_step("Initializing logger...", "PROGRESS")
        logging_config = self.config.get("logging", {})
        self.logger = ApplicationLogger(
            log_format=logging_config.get("format", "json"),
            database_path=logging_config.get("database_path")
        )
        log_step("Logger initialized", "SUCCESS")
        
        # LLM Decision Tracker
        log_step("Initializing LLM decision tracker...", "PROGRESS")
        self.decision_tracker = LLMDecisionTracker()
        log_step("LLM decision tracker initialized", "SUCCESS")
        
        # LLM Navigator
        log_step("Initializing LLM navigator...", "PROGRESS")
        self.llm_navigator = LLMNavigator(
            self.ollama_client,
            model=models.get("page_classifier", "llama3.2:3b"),
            decision_tracker=self.decision_tracker
        )
        log_step("LLM navigator initialized", "SUCCESS")
        
        self.max_applications_per_day = self.config.get("max_applications_per_day", 5)
        self.avoid_job_boards = self.config.get("avoid_job_boards", [])
        
        log_step("Agent initialization complete!", "SUCCESS")
    
    def _load_config(self, config_path: str) -> Dict[str, Any]:
        """Load configuration from JSON file"""
        if not os.path.exists(config_path):
            raise FileNotFoundError(f"Config file not found: {config_path}")
        
        with open(config_path, 'r') as f:
            return json.load(f)
    
    def _filter_indian_eligible_jobs(self, jobs: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Filter jobs to only include those eligible for Indian citizens"""
        eligible_jobs = []
        exclusion_keywords = [
            "us citizen", "us citizenship", "green card", "h1b sponsorship only",
            "no sponsorship", "citizenship required", "security clearance",
            "must be us citizen", "us work authorization required"
        ]
        
        for job in jobs:
            job_text = f"{job.get('title', '')} {job.get('description', '')}".lower()
            is_excluded = any(keyword in job_text for keyword in exclusion_keywords)
            if not is_excluded:
                eligible_jobs.append(job)
        
        return eligible_jobs
    
    def _check_keywords_in_content(self, content: str, job_titles: List[str], locations: List[str], url: str = "") -> bool:
        """
        Use LLM to check if page content is relevant to job titles/locations
        Logs decision for later analysis to extract hard-coded rules
        
        Args:
            content: Page content to analyze
            job_titles: List of job titles to search for
            locations: List of locations to search for
            url: URL of the page (for logging)
            
        Returns:
            True if LLM determines content is relevant, False otherwise
        """
        if not content:
            return False
        
        # Use LLM to make decision (instead of hard-coded matching)
        system_prompt = """You are a content relevance checker. Determine if a web page contains job postings or information relevant to specific job titles and locations.

Return JSON with:
- is_relevant: boolean (true if page mentions the job titles or locations in context of job postings)
- confidence: float 0.0-1.0
- reasoning: brief explanation
- found_keywords: list of job titles/locations found in content"""
        
        content_preview = content[:2000] if len(content) > 2000 else content
        
        prompt = f"""Analyze this page content and determine if it's relevant to these job titles and locations:

Job Titles: {', '.join(job_titles)}
Locations: {', '.join(locations)}

Page Content (preview):
{content_preview}

Is this page relevant? Does it contain job postings or information about these roles/locations?
Return JSON with is_relevant, confidence, reasoning, and found_keywords."""
        
        try:
            response = self.ollama_client.invoke(prompt, model="llama3.2:3b", system_prompt=system_prompt)
            
            # Parse JSON response
            import json
            import re
            parsed = None
            try:
                parsed = json.loads(response)
            except json.JSONDecodeError:
                # Try to extract JSON
                m = re.search(r'\{.*\}', response, re.S)
                if m:
                    try:
                        parsed = json.loads(m.group(0))
                    except:
                        parsed = None
            
            if parsed:
                is_relevant = parsed.get("is_relevant", False)
                confidence = parsed.get("confidence", 0.0)
                
                # Log decision for later analysis
                self.decision_tracker.log_decision(
                    decision_type="keyword_match",
                    input_data={
                        "job_titles": job_titles,
                        "locations": locations,
                        "content_length": len(content),
                        "content_preview": content_preview[:500]
                    },
                    llm_output=parsed,
                    final_decision=is_relevant,
                    context={
                        "url": url,
                        "confidence": confidence
                    }
                )
                
                # Only proceed if confident (threshold: 0.6)
                return is_relevant and confidence >= 0.6
            else:
                # Fallback to simple keyword matching if LLM fails
                content_lower = content.lower()
                for title in job_titles:
                    if title.lower() in content_lower:
                        return True
                for location in locations:
                    if location.lower() in content_lower:
                        return True
                return False
                
        except Exception as e:
            logger.exception(f"Error in LLM keyword check: {e}")
            # Fallback to simple matching
            content_lower = content.lower()
            for title in job_titles:
                if title.lower() in content_lower:
                    return True
            for location in locations:
                if location.lower() in content_lower:
                    return True
            return False
    
    def run(self):
        """Run the agent - REFACTORED FLOW"""
        log_step("="*60, "INFO")
        log_step("Starting Local AI Job Auto-Apply Agent", "PROGRESS")
        log_step("="*60, "INFO")
        log_step(f"Job Titles: {', '.join(self.config.get('job_titles', []))}", "INFO")
        log_step(f"Locations: {', '.join(self.config.get('locations', []))}", "INFO")
        log_step(f"Resume: {self.config.get('resume_path')}", "INFO")
        log_step("", "INFO")
        
        # Check daily limit
        log_step("Checking daily application limit...", "PROGRESS")
        applications_today = self.logger.get_application_count_today()
        log_step(f"Submitted applications today: {applications_today}/{self.max_applications_per_day}", "INFO")
        
        will_apply = applications_today < self.max_applications_per_day
        if not will_apply:
            log_step(f"Daily limit reached ({applications_today}/{self.max_applications_per_day})", "WARNING")
            log_step("Will still search and discover jobs for demonstration (but won't apply)", "INFO")
        
        # Start browser
        log_step("Starting browser (this may take a few seconds)...", "PROGRESS")
        try:
            self.browser_agent.start()
            log_step("Browser started successfully", "SUCCESS")
        except Exception as e:
            log_step(f"Failed to start browser: {e}", "ERROR")
            log_step("Make sure Playwright browsers are installed: playwright install chromium", "INFO")
            return
        
        try:
            # Check if we should use seed list
            use_seed_list = self.config.get("use_seed_list", False)
            seed_list_mode = self.config.get("seed_list_mode", "primary")  # "primary", "fallback", or "both"
            seed_list_path = self.config.get("seed_list_path", "./seed_companies.json")
            
            all_urls = []
            seed_urls = []
            
            # Load seed list if enabled
            if use_seed_list and seed_list_mode in ["primary", "both"]:
                try:
                    if os.path.exists(seed_list_path):
                        with open(seed_list_path, 'r', encoding='utf-8') as f:
                            seed_data = json.load(f)
                            seed_pages = seed_data.get("career_pages", [])
                            seed_urls = [page.get("url") for page in seed_pages if page.get("url")]
                            log_step(f"Loaded {len(seed_urls)} URLs from seed list: {seed_list_path}", "SUCCESS")
                        all_urls.extend(seed_urls)
                    else:
                        log_step(f"⚠️  Seed list file not found: {seed_list_path}", "WARNING")
                        log_step("   Falling back to search-based discovery...", "INFO")
                except Exception as e:
                    log_step(f"⚠️  Error loading seed list: {e}", "WARNING")
                    log_step("   Falling back to search-based discovery...", "INFO")
            
            # Search-based discovery (if seed list is not primary or if both modes)
            if not use_seed_list or seed_list_mode in ["fallback", "both"] or len(all_urls) == 0:
                # Step 1: Generate search queries with operators
                log_step("Generating search queries with operators...", "PROGRESS")
                log_step("This may take 10-15 seconds...", "INFO")
                start_time = time.time()
                queries = self.search_query_generator.generate_queries(
                    self.config.get("job_titles", []),
                    self.config.get("locations", []),
                    num_queries=12
                )
                elapsed = time.time() - start_time
                if len(queries) == 0:
                    log_step(f"⚠️  Generated 0 queries in {elapsed:.1f}s - check debug_ollama_response.txt", "WARNING")
                    if len(all_urls) == 0:
                        log_step("✗ CRITICAL: No queries generated and no seed URLs. Check Ollama connection and models.", "ERROR")
                        return
                    else:
                        log_step("   Continuing with seed list URLs only...", "INFO")
                else:
                    log_step(f"Generated {len(queries)} search queries in {elapsed:.1f}s", "SUCCESS")
                    for i, q in enumerate(queries[:5], 1):
                        log_step(f"  Query {i}: {q[:70]}...", "INFO")
                    
                    # Step 2: Search and collect URLs
                    log_step("Searching and collecting URLs...", "PROGRESS")
                    search_engines = self.config.get("search_engines", ["duckduckgo"])
                    search_urls = []
                    
                    for query_idx, query in enumerate(queries, 1):
                        log_step(f"Processing query {query_idx}/{len(queries)}: {query[:50]}...", "PROGRESS")
                        
                        for engine in search_engines:
                            try:
                                if engine == "duckduckgo":
                                    urls = self.browser_agent.search_duckduckgo(query, max_results=10)
                                elif engine == "brave":
                                    urls = self.browser_agent.search_brave(query, max_results=10)
                                else:
                                    continue
                                
                                log_step(f"  Found {len(urls)} URLs from search", "INFO")
                                
                                # Note: We'll apply all filters (Layer 0, 1, 2) after collecting all URLs
                                # This is more efficient than filtering per-query
                                search_urls.extend(urls)
                            except Exception as e:
                                log_step(f"  Error searching: {str(e)[:50]}", "ERROR")
                                continue
                        
                        # Limit total URLs
                        if len(search_urls) >= 50:
                            break
                    
                    all_urls.extend(search_urls)
                    log_step(f"Collected {len(search_urls)} URLs from search", "SUCCESS")
            
            # Summary of URLs collected
            if use_seed_list and len(seed_urls) > 0:
                log_step(f"Total URLs: {len(seed_urls)} from seed list + {len(all_urls) - len(seed_urls)} from search = {len(all_urls)} total", "INFO")
            else:
                log_step(f"Collected {len(all_urls)} total candidate URLs", "INFO")
            
            # FIX 6: Apply all filters BEFORE visiting (Layer 0, 1, 2)
            log_step("Applying URL filters (Layer 0, 1, 2)...", "PROGRESS")
            filtered_urls = self.search_query_generator.filter_urls(all_urls)
            filtered_count = len(all_urls) - len(filtered_urls)
            if filtered_count > 0:
                log_step(f"Filtered out {filtered_count} URLs (aggregators/job boards/ATS/enterprise)", "INFO")
            log_step(f"Remaining URLs to visit: {len(filtered_urls)}", "SUCCESS")
            
            if not filtered_urls:
                log_step("⚠️  No URLs remaining after filtering", "WARNING")
                log_step("   All URLs were filtered by Layer 0/1/2 filters", "INFO")
                return
            
            # Step 3: Visit pages and validate (Layer 3 + validation)
            log_step("Visiting pages and validating (Layer 3)...", "PROGRESS")
            valid_job_pages = []
            
            # Limit to 20 pages per session for stability
            max_pages = min(20, len(filtered_urls))
            for url_idx, url in enumerate(filtered_urls[:max_pages], 1):  # Visit first 20 filtered URLs
                try:
                    log_step(f"  Page {url_idx}/{max_pages}: {url[:60]}...", "PROGRESS")
                    
                    # Navigate to page first (needed to find links)
                    try:
                        self.browser_agent.navigate(url, max_retries=1)
                        # Wait for page to load
                        try:
                            self.browser_agent.page.wait_for_load_state("domcontentloaded", timeout=20000)
                        except:
                            pass
                    except Exception as e:
                        error_msg = str(e)[:100]
                        if "login" in error_msg.lower() or "sign in" in error_msg.lower():
                            log_step(f"    ✗ Login page detected - skipping", "INFO")
                        else:
                            log_step(f"    ✗ Failed to load page: {error_msg} - skipping", "ERROR")
                        continue
                    
                    # Check if page should be skipped (login/CAPTCHA)
                    if self.browser_agent.should_skip_page():
                        log_step(f"    ✗ Login/CAPTCHA page detected - skipping", "INFO")
                        continue
                    
                    # Use LLM Navigator to intelligently navigate to job listings
                    job_titles = self.config.get("job_titles", [])
                    locations = self.config.get("locations", [])
                    
                    log_step(f"    Using LLM to navigate to job listings...", "PROGRESS")
                    self.llm_navigator.reset_path()  # Reset for this page
                    
                    page_content = ""
                    final_url = url
                    max_navigation_steps = 3  # Limit navigation depth
                    navigation_success = False
                    
                    for nav_step in range(max_navigation_steps):
                        try:
                            # Get current page content
                            current_content = self.browser_agent.page.locator("body").inner_text()
                            current_url = self.browser_agent.page.url
                            
                            if not current_content or len(current_content) < 100:
                                log_step(f"    ⚠️  Page content too short - stopping navigation", "WARNING")
                                break
                            
                            # LLM analyzes page and decides action
                            log_step(f"    Navigation step {nav_step + 1}/{max_navigation_steps}: Analyzing page...", "PROGRESS")
                            action = self.llm_navigator.analyze_page_and_decide_action(
                                current_content,
                                current_url,
                                job_titles,
                                locations,
                                self.browser_agent.page
                            )
                            
                            action_type = action.get("action", "skip")
                            confidence = action.get("confidence", 0.0)
                            
                            log_step(f"    LLM decision: {action_type} (confidence: {confidence:.2f}) - {action.get('reasoning', '')[:50]}", "INFO")
                            
                            if action_type == "extract_jobs":
                                # This page has job listings, use it
                                log_step(f"    ✓ Found job listings page!", "SUCCESS")
                                page_content = current_content
                                final_url = current_url
                                navigation_success = True
                                break
                            
                            elif action_type == "click_link":
                                # Click a link to navigate
                                target_url = action.get("target", "")
                                if target_url and confidence >= 0.6:
                                    log_step(f"    → Clicking link: {target_url[:60]}...", "PROGRESS")
                                    result = self.llm_navigator.execute_action(
                                        action,
                                        self.browser_agent.page,
                                        current_url,
                                        job_titles,
                                        locations
                                    )
                                    
                                    if result.get("success"):
                                        log_step(f"    ✓ Navigated successfully", "SUCCESS")
                                        # Continue loop to analyze new page
                                        continue
                                    else:
                                        log_step(f"    ✗ Navigation failed: {result.get('message', '')}", "WARNING")
                                        break
                                else:
                                    log_step(f"    ✗ Low confidence or no target - stopping", "INFO")
                                    break
                            
                            elif action_type == "fill_search":
                                # Fill search form
                                log_step(f"    → Filling search form...", "PROGRESS")
                                result = self.llm_navigator.execute_action(
                                    action,
                                    self.browser_agent.page,
                                    current_url,
                                    job_titles,
                                    locations
                                )
                                
                                if result.get("success"):
                                    log_step(f"    ✓ Search executed successfully", "SUCCESS")
                                    page_content = result.get("content", "")
                                    final_url = result.get("new_url", current_url)
                                    navigation_success = True
                                    break
                                else:
                                    log_step(f"    ✗ Search failed: {result.get('message', '')}", "WARNING")
                                    break
                            
                            else:  # skip
                                log_step(f"    ✗ LLM decided to skip page", "INFO")
                                break
                        
                        except Exception as e:
                            log_step(f"    ✗ Error in navigation step: {str(e)[:50]}", "ERROR")
                            break
                    
                    if not navigation_success:
                        # Fallback: check if current page has keywords
                        try:
                            current_content = self.browser_agent.page.locator("body").inner_text()
                            if self._check_keywords_in_content(current_content, job_titles, locations, final_url):
                                log_step(f"    ✓ Fallback: Keywords found on current page", "SUCCESS")
                                page_content = current_content
                                navigation_success = True
                            else:
                                log_step(f"    ✗ No keywords found - skipping", "INFO")
                                continue
                        except:
                            log_step(f"    ✗ Could not process page - skipping", "INFO")
                            continue
                    
                    if not page_content:
                        log_step(f"    ✗ No content extracted - skipping", "INFO")
                        continue
                    
                    # Update url variable for rest of processing
                    url = final_url
                    
                    # Layer 3: LLM ownership classification
                    log_step(f"    Checking page ownership (Layer 3, may take 10-15s)...", "PROGRESS")
                    ownership_start = time.time()
                    ownership = self.page_ownership_classifier.classify(page_content, url)
                    ownership_elapsed = time.time() - ownership_start
                    
                    # Fixed classifier decision condition (check False first, then confidence)
                    is_company_owned = ownership.get("is_company_owned", ownership.get("company_owned", False))
                    ownership_confidence = ownership.get("confidence", 0.0)
                    
                    if is_company_owned is False:
                        log_step(f"    ✗ Not company-owned (LLM determined False) - skipping", "INFO")
                        continue
                    
                    if ownership_confidence < 0.7:
                        log_step(f"    ✗ Low confidence (confidence: {ownership_confidence:.2f}, required: 0.7) - skipping", "INFO")
                        continue
                    
                    log_step(f"    ✓ Company-owned page (confidence: {ownership_confidence:.2f}) in {ownership_elapsed:.1f}s", "SUCCESS")
                    
                    # Validate if it's a job posting
                    log_step(f"    Validating job posting (may take 10-15s)...", "PROGRESS")
                    validation_start = time.time()
                    validation = self.job_page_validator.validate(page_content, url)
                    validation_elapsed = time.time() - validation_start
                    
                    if not validation["is_job_posting"] or not validation["has_apply_action"]:
                        log_step(f"    ✗ Not a valid job posting - skipping", "INFO")
                        continue
                    
                    log_step(f"    ✓ Valid job posting with apply action (confidence: {validation['confidence']:.2f}) in {validation_elapsed:.1f}s", "SUCCESS")
                    
                    # Extract job info
                    log_step(f"    Extracting job details (may take 15-25s)...", "PROGRESS")
                    extraction_start = time.time()
                    extraction = self.job_extractor.extract_jobs(page_content, url)
                    extraction_elapsed = time.time() - extraction_start
                    
                    if extraction.get("jobs"):
                        # Filter for Indian eligibility
                        filtered_jobs = self._filter_indian_eligible_jobs(extraction.get("jobs", []))
                        # Deduplicate
                        unique_jobs = self.job_deduplicator.filter_duplicates(filtered_jobs)
                        
                        if unique_jobs:
                            log_step(f"    ✓ Found {len(unique_jobs)} eligible, unique jobs in {extraction_elapsed:.1f}s", "SUCCESS")
                            valid_job_pages.append({
                                "url": url,
                                "content": page_content,
                                "jobs": unique_jobs
                            })
                        else:
                            log_step(f"    No eligible unique jobs", "INFO")
                    else:
                        log_step(f"    No jobs extracted", "INFO")
                except Exception as e:
                    log_step(f"    Error processing page: {str(e)[:100]}", "ERROR")
                    continue
                
                # Stop if we have enough jobs
                total_jobs = sum(len(cp.get("jobs", [])) for cp in valid_job_pages)
                if total_jobs >= 20:
                    log_step(f"Found enough jobs ({total_jobs}), stopping", "INFO")
                    break
            
            # Collect all jobs
            all_jobs = []
            for page in valid_job_pages:
                all_jobs.extend(page.get("jobs", []))
            
            log_step(f"Total unique jobs found: {len(all_jobs)}", "SUCCESS")
            
            if not all_jobs:
                log_step("⚠️  No jobs found after filtering and validation", "WARNING")
                log_step("   This might be due to:", "INFO")
                log_step("   - All results filtered by 3-layer defense", "INFO")
                log_step("   - Pages not passing ownership/validation checks", "INFO")
                log_step("   - No jobs eligible for Indian citizens", "INFO")
                return
            
            # Match jobs with resume
            log_step("Matching jobs with resume using LLM...", "PROGRESS")
            log_step("This may take a while depending on number of jobs...", "INFO")
            start_time = time.time()
            matched_jobs = self.job_matcher.filter_jobs(all_jobs)
            elapsed = time.time() - start_time
            log_step(f"Matched {len(matched_jobs)} jobs in {elapsed:.1f}s (score >= {self.config.get('min_match_score', 0.7)})", "SUCCESS")
            
            # Apply to jobs
            applications_today = self.logger.get_application_count_today()
            remaining_slots = max(0, self.max_applications_per_day - applications_today)
            
            if remaining_slots <= 0:
                log_step(f"Daily limit reached ({applications_today}/{self.max_applications_per_day})", "WARNING")
                log_step("Showing matched jobs (but skipping applications):", "INFO")
                for i, job in enumerate(matched_jobs[:5], 1):
                    match_score = job.get('match_result', {}).get('match_score', 0)
                    log_step(f"  {i}. {job.get('title')} at {job.get('company', 'Unknown')} (Score: {match_score:.2f})", "INFO")
                return
            
            log_step(f"Starting job applications (remaining slots: {remaining_slots})...", "PROGRESS")
            
            for i, job in enumerate(matched_jobs[:remaining_slots], 1):
                current_count = self.logger.get_application_count_today()
                if current_count >= self.max_applications_per_day:
                    log_step("Daily limit reached during application loop", "WARNING")
                    break
                
                log_step(f"Application {i}/{min(len(matched_jobs), remaining_slots)}: {job.get('title')} at {job.get('company', 'Unknown')}", "PROGRESS")
                
                try:
                    # Generate application content
                    log_step(f"  Generating application content (may take 20-40s)...", "PROGRESS")
                    start_time = time.time()
                    application_content = self.application_generator.generate_application_content(job)
                    elapsed = time.time() - start_time
                    log_step(f"  Application content generated in {elapsed:.1f}s", "SUCCESS")
                    
                    # Apply to job
                    log_step(f"  Navigating to job page and applying...", "PROGRESS")
                    resume_path = self.config.get("resume_path")
                    result = self.browser_agent.apply_to_job(
                        job.get("url", ""),
                        application_content,
                        resume_path
                    )
                    
                    # Log application
                    log_data = {
                        "job_title": job.get("title", ""),
                        "company": job.get("company", ""),
                        "job_url": job.get("url", ""),
                        "status": result.get("status", "failed"),
                        "match_score": job.get("match_result", {}).get("match_score", 0.0),
                        "timestamp": result.get("timestamp", ""),
                        "reason": result.get("reason", ""),
                        "application_data": {
                            "match_result": job.get("match_result", {}),
                            "application_content": application_content
                        }
                    }
                    
                    self.logger.log_application(log_data)
                    applications_today += 1
                    
                    if result.get("status") == "submitted":
                        log_step(f"  Application submitted successfully", "SUCCESS")
                    elif result.get("status") == "skipped":
                        log_step(f"  Application skipped: {result.get('reason')}", "WARNING")
                    else:
                        log_step(f"  Application failed: {result.get('reason')}", "ERROR")
                
                except Exception as e:
                    log_step(f"  Error applying to job: {str(e)[:100]}", "ERROR")
                    continue
            
            log_step("="*60, "INFO")
            submitted_count = self.logger.get_application_count_today()
            total_count = len(self.logger.get_applications_today())
            log_step(f"Session complete! Submitted: {submitted_count}/{self.max_applications_per_day}, Total logged: {total_count}", "SUCCESS")
            
            # Export LLM decisions for analysis
            try:
                stats = self.decision_tracker.get_statistics()
                if stats.get("total", 0) > 0:
                    export_file = self.decision_tracker.export_for_analysis()
                    log_step(f"📊 LLM decisions logged: {stats['total']} total", "INFO")
                    log_step(f"   Export saved to: {export_file}", "INFO")
                    log_step(f"   True: {stats.get('true_count', 0)}, False: {stats.get('false_count', 0)}", "INFO")
            except Exception as e:
                logger.exception(f"Error exporting decisions: {e}")
            
            log_step("="*60, "INFO")
        
        except KeyboardInterrupt:
            log_step("\nInterrupted by user", "WARNING")
        except Exception as e:
            log_step(f"Error: {e}", "ERROR")
            import traceback
            traceback.print_exc()
        finally:
            # Stop browser
            log_step("Stopping browser...", "PROGRESS")
            try:
                self.browser_agent.stop()
                log_step("Browser stopped", "SUCCESS")
            except:
                pass


def main():
    """Main entry point"""
    try:
        log_step("="*60, "INFO")
        log_step("Local AI Job Auto-Apply Agent", "PROGRESS")
        log_step("="*60, "INFO")
        log_step("", "INFO")
        
        agent = JobApplicationAgent()
        log_step("", "INFO")
        agent.run()
    except KeyboardInterrupt:
        log_step("\nInterrupted by user", "WARNING")
        sys.exit(0)
    except Exception as e:
        log_step(f"Fatal error: {e}", "ERROR")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()

