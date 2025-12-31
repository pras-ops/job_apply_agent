"""
Main orchestrator - REFACTORED VERSION
This replaces the old flow with the new specification
"""
import json
import os
import sys
import time
from typing import Dict, Any, List
from pathlib import Path
from datetime import datetime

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
        self.browser_agent = BrowserAgent(
            headless=browser_config.get("headless", False),
            slow_mo=browser_config.get("slow_mo", 100),
            timeout=browser_config.get("timeout", 30000)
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
        applications_today = self.logger.get_application_count_today(only_submitted=True)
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
            # Step 1: Generate search queries with operators
            log_step("Generating search queries with operators...", "PROGRESS")
            log_step("This may take 10-15 seconds...", "INFO")
            start_time = time.time()
            queries = self.search_query_generator.generate_queries(
                self.config.get("job_titles", []),
                self.config.get("locations", []),
                num_queries=15
            )
            elapsed = time.time() - start_time
            log_step(f"Generated {len(queries)} search queries in {elapsed:.1f}s", "SUCCESS")
            for i, q in enumerate(queries[:5], 1):
                log_step(f"  Query {i}: {q[:70]}...", "INFO")
            
            # Step 2: Search and collect URLs
            log_step("Searching and collecting URLs...", "PROGRESS")
            all_urls = []
            search_engines = self.config.get("search_engines", ["duckduckgo"])
            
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
                        
                        # Apply 3-layer filtering (Layers 1 & 2)
                        filtered_urls = self.search_query_generator.filter_urls(urls)
                        blocked_count = len(urls) - len(filtered_urls)
                        if blocked_count > 0:
                            log_step(f"  Filtered out {blocked_count} blocked URLs (job boards/ATS/enterprise)", "INFO")
                        
                        all_urls.extend(filtered_urls)
                    except Exception as e:
                        log_step(f"  Error searching: {str(e)[:50]}", "ERROR")
                        continue
                
                # Limit total URLs
                if len(all_urls) >= 50:
                    break
            
            log_step(f"Collected {len(all_urls)} candidate URLs after filtering", "SUCCESS")
            
            # Step 3: Visit pages and validate (Layer 3 + validation)
            log_step("Visiting pages and validating...", "PROGRESS")
            valid_job_pages = []
            
            for url_idx, url in enumerate(all_urls[:30], 1):  # Visit first 30 URLs
                try:
                    log_step(f"  Page {url_idx}/{min(30, len(all_urls))}: {url[:60]}...", "PROGRESS")
                    
                    # Get page content
                    page_content = self.browser_agent.get_page_content(url)
                    log_step(f"    Content retrieved ({len(page_content)} chars)", "INFO")
                    
                    # Layer 3: LLM ownership classification
                    log_step(f"    Checking page ownership (Layer 3, may take 10-15s)...", "PROGRESS")
                    ownership_start = time.time()
                    ownership = self.page_ownership_classifier.classify(page_content, url)
                    ownership_elapsed = time.time() - ownership_start
                    
                    if not ownership["is_company_owned"] or ownership["confidence"] < 0.6:
                        log_step(f"    ✗ Not company-owned (confidence: {ownership['confidence']:.2f}) - skipping", "INFO")
                        continue
                    
                    log_step(f"    ✓ Company-owned page (confidence: {ownership['confidence']:.2f}) in {ownership_elapsed:.1f}s", "SUCCESS")
                    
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
            applications_today = self.logger.get_application_count_today(only_submitted=True)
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
                current_count = self.logger.get_application_count_today(only_submitted=True)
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
            submitted_count = self.logger.get_application_count_today(only_submitted=True)
            total_count = self.logger.get_application_count_today(only_submitted=False)
            log_step(f"Session complete! Submitted: {submitted_count}/{self.max_applications_per_day}, Total logged: {total_count}", "SUCCESS")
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

