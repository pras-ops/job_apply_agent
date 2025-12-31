"""
Orchestrator Agent - High-level agent that coordinates all sub-agents
"""
import time
import asyncio
from typing import Dict, Any, List, Optional
from datetime import datetime
import urllib.parse

from agent.ollama_client import OllamaClient
from agents.search_agent import SearchAgent
from agents.filter_agent import FilterAgent
from agents.extract_agent import ExtractAgent
from agents.match_agent import MatchAgent
from agents.apply_agent import ApplyAgent
from agents.memory_agent import MemoryAgent
from agents.excel_exporter import ExcelExporter
from agents.data_validator import DataValidator


from agents.discovery_agent import DiscoveryAgent

class OrchestratorAgent:
    """
    High-level orchestrator that manages the multi-agent workflow
    
    Goal: Apply to relevant jobs based on resume and conditions
    """
    
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize orchestrator with configuration
        
        Args:
            config: Configuration dictionary
        """
        self.config = config
        self.goal = {
            "objective": "Apply to relevant jobs",
            "constraints": {
                "max_daily_applies": config.get("max_applications_per_day", 5),
                "avoid_ATS_only_sites": config.get("avoid_ATS_only_sites", True),
                "job_titles": config.get("job_titles", []),
                "locations": config.get("locations", [])
            }
        }
        
        # Initialize Ollama client
        self.ollama_client = OllamaClient(
            base_url=config.get("ollama_base_url", "http://localhost:11434")
        )
        
        # Initialize sub-agents
        models = config.get("models", {})
        
        print("   🔍 Initializing Search Agent...")
        self.search_agent = SearchAgent(
            self.ollama_client,
            model=models.get("navigation", models.get("page_classifier", "deepseek-r1:1.5b")),
            config=config
        )
        print("      ✓ Search Agent initialized")
        
        print("   🕵️  Initializing Discovery Agent...")
        self.discovery_agent = DiscoveryAgent(
            self.ollama_client,
            config=config
        )
        print("      ✓ Discovery Agent initialized")
        
        print("   🔎 Initializing Filter Agent...")
        self.filter_agent = FilterAgent(
            self.ollama_client,
            model=models.get("navigation", models.get("page_classifier", "deepseek-r1:1.5b")),
            config=config
        )
        print("      ✓ Filter Agent initialized")
        
        print("   📄 Initializing Extract Agent...")
        self.extract_agent = ExtractAgent(
            self.ollama_client,
            model=models.get("job_extractor", "llama3.2:3b"),
            navigation_model=models.get("navigation", models.get("page_classifier", "deepseek-r1:1.5b"))
        )
        print("      ✓ Extract Agent initialized")
        
        print("   🎯 Initializing Match Agent...")
        self.match_agent = MatchAgent(
            self.ollama_client,
            resume_data=config.get("resume_data"),
            min_match_score=config.get("min_match_score", 0.7),
            model=models.get("job_matcher", "deepseek-r1:1.5b")
        )
        print("      ✓ Match Agent initialized")
        
        # Initialize Apply Agent if configured
        self.apply_agent = None
        if config.get("auto_apply", False):
            print("   🚀 Initializing Apply Agent...")
            from agents.apply_agent import ApplyAgent
            self.apply_agent = ApplyAgent(
                config=config,
                ollama_client=self.ollama_client,
                model=models.get("cover_letter", "llama3.1:8b")
            )
            print("      ✓ Apply Agent initialized")
        else:
            self.apply_agent_config = {
                "config": config,
                "ollama_client": self.ollama_client,
                "model": models.get("cover_letter", "llama3.1:8b")
            }
        
        print("   💾 Initializing Memory Agent...")
        self.memory_agent = MemoryAgent(
            log_format=config.get("logging", {}).get("format", "json"),
            database_path=config.get("logging", {}).get("database_path")
        )
        print("      ✓ Memory Agent initialized")
        
        print("   📊 Initializing Excel Exporter...")
        self.excel_exporter = ExcelExporter(
            output_dir=config.get("export_dir", "./exports")
        )
        print("      ✓ Excel Exporter initialized")
        
        print("   ✅ Initializing Data Validator...")
        self.data_validator = DataValidator()
        print("      ✓ Data Validator initialized")
        
        print("   📋 Initializing Question Answering Agent...")
        from agent.question_answering import QuestionAnsweringAgent
        self.question_agent = QuestionAnsweringAgent(
            questions_file=config.get("questions_file", "./config/questions.yaml"),
            ollama_client=self.ollama_client,
            model=models.get("question_answering", "llama3.1:8b")
        )
        print("      ✓ Question Answering Agent initialized")
        
        print("   📝 Initializing Resume Generator...")
        from agent.resume_generator import ResumeGenerator
        self.resume_generator = ResumeGenerator(
            ollama_client=self.ollama_client,
            model=models.get("cover_letter", "llama3.1:8b")
        )
        print("      ✓ Resume Generator initialized")
        
        print("   🔍 Initializing Extraction Validator...")
        from agents.extraction_validator import ExtractionValidator
        self.extraction_validator = ExtractionValidator(
            ollama_client=self.ollama_client,
            model=models.get("page_classifier", "deepseek-r1:1.5b")
        )
        print("      ✓ Extraction Validator initialized")
        
        print("   ⚖️ Initializing Scoring Agent...")
        from agents.scoring_agent import ScoringAgent
        self.scoring_agent = ScoringAgent(
            self.ollama_client,
            model=models.get("job_matcher", "deepseek-r1:1.5b"),
            config=config
        )
        print("      ✓ Scoring Agent initialized")
        
        # State tracking
        self.session_stats = {
            "urls_discovered": 0,
            "urls_filtered": 0,
            "pages_visited": 0,
            "jobs_extracted": 0,
            "jobs_matched": 0,
            "applications_submitted": 0,
            "applications_skipped": 0,
            "start_time": time.time()
        }
    
    async def run(self):
        """
        Main orchestrator loop - autonomous agent workflow
        """
        print("="*60)
        print("🤖 Autonomous Job Application Agent")
        print("="*60)
        print(f"Goal: {self.goal['objective']}")
        print(f"Constraints: {self.goal['constraints']}")
        print("="*60)
        print()
        
        try:
            # Check daily limit
            applications_today = self.memory_agent.get_application_count_today()
            remaining_slots = max(0, self.goal['constraints']['max_daily_applies'] - applications_today)
            
            if remaining_slots <= 0:
                print(f"⚠️  Daily limit reached ({applications_today}/{self.goal['constraints']['max_daily_applies']})")
                print("   Discovery will continue, but applications are paused")
                return
            
            print(f"📊 Remaining application slots: {remaining_slots}")
            print()
            
            # Agentic loop
            iteration = 0
            max_iterations = 50  # Increased for exhaustive search
            
            # Discovery constraints (Dynamic)
            dynamic_job_titles = list(self.goal['constraints']['job_titles'])
            dynamic_locations = list(self.goal['constraints']['locations'])
            discovered_leads = [] # List of companies/URLs to explore further
            
            while iteration < max_iterations:
                iteration += 1
                print(f"\n🔄 Iteration {iteration}/{max_iterations}")
                print("-" * 60)
                
                # Step 0: Incorporate discovered leads into search agent's seeds if any
                if discovered_leads:
                    # Filter for new unique career pages
                    new_seeds = [l for l in discovered_leads if l not in self.search_agent.seed_urls]
                    if new_seeds:
                        self.search_agent.seed_urls.extend(new_seeds[:20]) # Limit splash
                
                # Step 1: Search Agent - Discover URLs
                print(f"🔍 [Search Agent] Discovering job pages (Titles: {len(dynamic_job_titles)}, Locations: {len(dynamic_locations)})...")
                filtering_config = self.config.get("filtering", {})
                urls = await self.search_agent.discover_urls(
                    job_titles=dynamic_job_titles,
                    locations=dynamic_locations,
                    include_job_boards=filtering_config.get("include_linkedin", True) or filtering_config.get("include_naukri", True)
                )
                self.session_stats["urls_discovered"] += len(urls)
                print(f"   ✓ Discovered {len(urls)} candidate URLs from seeds/boards")
                
                # Step 1.5: Discovery Agent - Hybrid Mode (Google Dorks)
                if self.config.get("discovery_mode") == "hybrid":
                    print("\n🕵️  [Discovery Agent] Running Hybrid Discovery (Google Dorks)...")
                    # Ensure browser is ready (reuse filter agent's browser or star new one)
                    browser_agent = self.filter_agent.browser_agent
                    if not self.filter_agent._browser_started:
                        await browser_agent.start()
                        self.filter_agent._browser_started = True
                        
                    dork_urls = await self.discovery_agent.discover_jobs(browser_agent)
                    urls.extend(dork_urls)
                    self.session_stats["urls_discovered"] += len(dork_urls)
                    print(f"   ✓ Added {len(dork_urls)} URLs from Google Dorks")
                
                if not urls:
                    print("   ⚠️  No URLs discovered. Stopping.")
                    break
                
                # Step 2: Filter Agent - Classify and filter URLs
                print("\n🔎 [Filter Agent] Filtering URLs...")
                filtered_urls = self.filter_agent.filter_urls(urls)
                filtered_count = len(urls) - len(filtered_urls)
                self.session_stats["urls_filtered"] += filtered_count
                print(f"   ✓ Filtered out {filtered_count} URLs")
                print(f"   ✓ {len(filtered_urls)} URLs remaining")
                
                if not filtered_urls:
                    print("   ⚠️  All URLs filtered, trying different search...")
                    await asyncio.sleep(2)
                    continue
                
                # Step 3: Visit pages and extract jobs ONE BY ONE for immediate persistence
                print("\n📄 [Extract Agent] Processing pages and extracting jobs...")
                browser_agent = self.filter_agent.browser_agent
                
                if not self.filter_agent._browser_started:
                    await browser_agent.start()
                    self.filter_agent._browser_started = True
                
                max_url_limit = 100
                job_titles = self.goal['constraints']['job_titles']
                locations = self.goal['constraints']['locations']
                
                iteration_jobs = [] # To track jobs found in THIS iteration for Excel export
                
                for url_idx, url in enumerate(filtered_urls[:max_url_limit], 1):
                    print(f"\n   [{url_idx}/{len(filtered_urls[:max_url_limit])}] Processing: {url[:60]}...")
                    
                    try:
                        # 1. Extract jobs from THIS URL
                        jobs = await self.extract_agent.extract_jobs_from_url(url, browser_agent, job_titles, locations)
                        if not jobs:
                            print(f"      ⚠️  No jobs found at {url[:40]}")
                            continue

                        print(f"      ✓ Extracted {len(jobs)} job(s). Scoring and Logging...")
                        
                        # 2. Score and Log EACH job immediately
                        for job in jobs:
                            try:
                                # Validate and fix job data BEFORE processing
                                job = self.data_validator.validate_and_fix_job(job, url)
                                
                                # Add source information
                                job_url = job.get("url", "")
                                if "linkedin.com" in job_url:
                                    job["source"] = "linkedin"
                                elif "naukri.com" in job_url:
                                    job["source"] = "naukri"
                                elif "indeed.com" in job_url:
                                    job["source"] = "indeed"
                                else:
                                    job["source"] = "career_page"
                                
                                job["timestamp"] = datetime.now().isoformat()
                                job["status"] = "discovered"
                                
                                # Match and Score
                                match_result = self.match_agent.job_matcher.match(job)
                                job["match_score"] = match_result.get("match_score", 0.0)
                                
                                try:
                                    score_result = await self.scoring_agent.score_job(job)
                                    job["score"] = score_result.get("score", int(job["match_score"] * 100))
                                    job["reasoning"] = score_result.get("reasoning", "")
                                except Exception as score_err:
                                    job["score"] = int(job["match_score"] * 100)
                                    job["reasoning"] = f"Basic match: {job['match_score']:.2f}"
                                
                                # Check if we should apply
                                if self.apply_agent and job["match_score"] >= self.config.get("min_match_score", 0.7):
                                    # Platform exclusion: Skip LinkedIn/Naukri for applying as requested
                                    job_url = job.get("url", "").lower()
                                    is_job_board = any(x in job_url for x in ["linkedin.com", "naukri.com", "indeed.com"])
                                    
                                    if is_job_board:
                                        print(f"         ℹ️  Skipping auto-apply for job board: {job_url[:30]}...")
                                        job["status"] = "skipped_policy"
                                    else:
                                        # Tweak resume for this job
                                        print(f"         🎨 Tailoring resume for: {job.get('title')}...")
                                        base_resume = ""
                                        resume_path = self.config.get("resume_path", "")
                                        if os.path.exists(resume_path):
                                            with open(resume_path, 'r', encoding='utf-8', errors='ignore') as f:
                                                base_resume = f.read()
                                        
                                        # Use ResumeGenerator to tweak (it already has instructions not to invent stuff)
                                        tailored_resume_text = self.resume_generator.tailor_resume(
                                            base_resume=base_resume,
                                            job_description=job.get("description", ""),
                                            job_requirements=job.get("requirements", "")
                                        )
                                        
                                        # Save tailored resume to a temporary file
                                        import tempfile
                                        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False, encoding='utf-8') as tmp:
                                            tmp.write(tailored_resume_text)
                                            tailored_path = tmp.name
                                        
                                        # Temporarily update config with tailored resume path for ApplyAgent
                                        original_resume_path = self.config.get("resume_path")
                                        self.config["resume_path"] = tailored_path
                                        self.apply_agent.config["resume_path"] = tailored_path
                                        
                                        print(f"         🚀 Applying to: {job.get('title')} @ {job.get('company')}...")
                                        apply_result = await self.apply_agent.apply_to_job(job)
                                        
                                        # Restore original resume path
                                        self.config["resume_path"] = original_resume_path
                                        self.apply_agent.config["resume_path"] = original_resume_path
                                        
                                        if apply_result.get("status") == "success":
                                            print(f"         ✅ Application SUBMITTED successfully!")
                                            self.session_stats["applications_submitted"] += 1
                                            job["status"] = "applied"
                                        else:
                                            print(f"         ❌ Application failed: {apply_result.get('reason')}")
                                            job["status"] = "failed"
                                            self.session_stats["applications_skipped"] += 1
                                
                                # IMMEDIATE PERSISTENCE
                                self.memory_agent.log_application({
                                    "job_title": job.get("title", ""),
                                    "company": job.get("company", ""),
                                    "job_url": job.get("url", ""),
                                    "status": job["status"],
                                    "match_score": job.get("match_score", 0.0),
                                    "score": job.get("score", 0),
                                    "timestamp": job["timestamp"],
                                    "reason": f"{job['status'].title()} (Score: {job.get('score', 0)})",
                                    "application_data": {
                                        "location": job.get("location", ""),
                                        "description": job.get("description", ""),
                                        "source": job["source"],
                                        "reasoning": job.get("reasoning", ""),
                                        "skills": job.get("skills", []),
                                        "salary": job.get("salary", ""),
                                        "experience": job.get("experience", "")
                                    }
                                })
                                
                                iteration_jobs.append(job)
                                self.session_stats["jobs_extracted"] += 1
                                if job["match_score"] >= self.config.get("min_match_score", 0.7):
                                    self.session_stats["jobs_matched"] += 1
                                    
                                print(f"         ✓ Logged: {job.get('title')} @ {job.get('company')} ({job['status']})")
                            
                            except Exception as job_err:
                                print(f"         ✗ Error processing individual job: {job_err}")
                                continue
                                
                    except Exception as url_err:
                        print(f"      ✗ Error processing URL {url[:40]}: {url_err}")
                        continue

                # Step 5: Export iteration results to Excel
                if iteration_jobs:
                    print(f"\n📊 [Excel Exporter] Exporting {len(iteration_jobs)} jobs from this iteration...")
                    try:
                        excel_path = self.excel_exporter.export_jobs_to_excel(iteration_jobs)
                        print(f"   ✓ Jobs exported to: {excel_path}")
                    except Exception as e:
                        print(f"   ✗ Excel export error: {e}")
                    
                    # Step 6: Adaptive Discovery Analysis (The "Intelligence" Layer)
                if iteration_jobs:
                    analysis = await self.search_agent.generate_adaptive_queries(iteration_jobs)
                    
                    # Update titles and locations if they have high confidence suggestions
                    new_titles = [t for t in analysis.get("titles", []) if t not in dynamic_job_titles]
                    dynamic_job_titles.extend(new_titles[:2]) # Slowly expand
                    
                    new_locs = [l for l in analysis.get("locations", []) if l not in dynamic_locations]
                    dynamic_locations.extend(new_locs[:1])
                    
                    # Store companies to look for in next iteration
                    for company in analysis.get("companies", []):
                        # Generate a potential career page search or dork for this company
                        discovered_leads.append(f"https://www.google.com/search?q={urllib.parse.quote(company + ' careers')}")
                
                
                # Discovery only - no application step
                # We continue search regardless of match counts until iterations are done
                
                # Check if we should continue
                if iteration >= max_iterations:
                    print(f"\n✅ Reached maximum iterations ({max_iterations}) - stopping")
                    break
                
                # Brief pause between iterations
                await asyncio.sleep(1)
            
            # Final summary
            self._print_session_summary()
        
        except KeyboardInterrupt:
            print("\n\n⚠️  Interrupted by user")
            self._print_session_summary()
        except Exception as e:
            print(f"\n\n✗ Error: {e}")
            import traceback
            traceback.print_exc()
            self._print_session_summary()
        finally:
            # Cleanup
            if self.apply_agent:
                await self.apply_agent.cleanup()
            
            # Cleanup browser agents (deterministic cleanup)
            if hasattr(self, 'filter_agent') and self.filter_agent.browser_agent and self.filter_agent._browser_started:
                await self.filter_agent.browser_agent.stop()
                self.filter_agent._browser_started = False
    
    def _print_session_summary(self):
        """Print session statistics"""
        elapsed = time.time() - self.session_stats["start_time"]
        
        print("\n" + "="*60)
        print("📊 Session Summary")
        print("="*60)
        print(f"URLs Discovered: {self.session_stats['urls_discovered']}")
        print(f"URLs Filtered: {self.session_stats['urls_filtered']}")
        print(f"Pages Visited: {self.session_stats['pages_visited']}")
        print(f"Jobs Extracted: {self.session_stats['jobs_extracted']}")
        print(f"Jobs Matched: {self.session_stats['jobs_matched']}")
        print(f"Applications Submitted: {self.session_stats['applications_submitted']}")
        print(f"Applications Skipped: {self.session_stats['applications_skipped']}")
        print(f"Time Elapsed: {elapsed:.1f}s")
        print("="*60)

