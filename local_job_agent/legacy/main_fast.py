"""
Fast test version of the agent with optimizations
"""
import json
import os
import sys
from typing import Dict, Any, List
from pathlib import Path

from agent.ollama_client import OllamaClient
from agent.search_agent import SearchAgent
from agent.page_classifier import PageClassifier
from agent.job_extractor import JobExtractor
from agent.resume_parser import ResumeParser
from agent.job_matcher import JobMatcher
from agent.application_generator import ApplicationGenerator
from agent.browser_agent import BrowserAgent
from agent.logger import ApplicationLogger


class JobApplicationAgent:
    """
    Main orchestrator for the job application agent (Fast Test Version)
    """
    
    def __init__(self, config_path: str = "config.json"):
        """
        Initialize the agent
        
        Args:
            config_path: Path to configuration file
        """
        self.config = self._load_config(config_path)
        self.ollama_client = OllamaClient(
            base_url=self.config.get("ollama_base_url", "http://localhost:11434")
        )
        
        # Initialize components
        models = self.config.get("models", {})
        self.search_agent = SearchAgent(
            self.ollama_client,
            self.config.get("job_titles", []),
            self.config.get("locations", []),
            model=models.get("page_classifier", "llama3.2:3b")
        )
        self.page_classifier = PageClassifier(
            self.ollama_client,
            model=models.get("page_classifier", "llama3.2:3b")
        )
        self.job_extractor = JobExtractor(
            self.ollama_client,
            model=models.get("job_extractor", "llama3.2:3b")
        )
        
        # Parse resume
        resume_path = self.config.get("resume_path")
        if not resume_path or not os.path.exists(resume_path):
            raise FileNotFoundError(f"Resume not found: {resume_path}")
        
        print("📄 Parsing resume...")
        resume_parser = ResumeParser(
            self.ollama_client,
            model=models.get("resume_parser", "llama3.2:3b")
        )
        self.resume_data = resume_parser.parse(resume_path)
        print(f"✓ Resume parsed: {len(self.resume_data.get('skills', []))} skills found")
        
        self.job_matcher = JobMatcher(
            self.ollama_client,
            self.resume_data,
            min_match_score=self.config.get("min_match_score", 0.7)
        )
        
        # Personal info
        self.personal_info = {
            "name": self.config.get("personal_info", {}).get("name", "Your Name"),
            "email": self.config.get("personal_info", {}).get("email", "your.email@example.com")
        }
        
        self.application_generator = ApplicationGenerator(
            self.ollama_client,
            self.resume_data,
            self.personal_info,
            model=models.get("cover_letter", "llama3.1:8b")
        )
        
        # Browser agent
        browser_config = self.config.get("browser", {})
        self.browser_agent = BrowserAgent(
            headless=browser_config.get("headless", False),
            slow_mo=browser_config.get("slow_mo", 50),  # Faster
            timeout=browser_config.get("timeout", 20000)  # Shorter timeout
        )
        
        # Logger
        logging_config = self.config.get("logging", {})
        self.logger = ApplicationLogger(
            log_format=logging_config.get("format", "json"),
            database_path=logging_config.get("database_path")
        )
        
        self.max_applications_per_day = self.config.get("max_applications_per_day", 2)
        self.avoid_job_boards = self.config.get("avoid_job_boards", [])
    
    def _load_config(self, config_path: str) -> Dict[str, Any]:
        """Load configuration from JSON file"""
        if not os.path.exists(config_path):
            raise FileNotFoundError(f"Config file not found: {config_path}. Please copy config.json.example to config.json")
        
        with open(config_path, 'r') as f:
            return json.load(f)
    
    def run(self):
        """Run the agent (fast test version)"""
        print("🚀 Starting Local AI Job Auto-Apply Agent (Fast Test Mode)")
        print(f"📋 Job Titles: {', '.join(self.config.get('job_titles', []))}")
        print(f"📍 Locations: {', '.join(self.config.get('locations', []))}")
        print(f"📄 Resume: {self.config.get('resume_path')}")
        print()
        
        # Check daily limit
        applications_today = self.logger.get_application_count_today()
        if applications_today >= self.max_applications_per_day:
            print(f"⚠️  Daily limit reached ({applications_today}/{self.max_applications_per_day})")
            return
        
        # Start browser
        print("🌐 Starting browser...")
        try:
            self.browser_agent.start()
        except Exception as e:
            print(f"❌ Error starting browser: {e}")
            print("💡 Make sure Playwright browsers are installed: playwright install chromium")
            return
        
        try:
            # Generate search queries (limited)
            print("🔍 Generating search queries...")
            queries = self.search_agent.generate_search_queries(num_queries=2)  # Only 2 queries
            print(f"✓ Generated {len(queries)} search queries: {queries[:2]}")
            
            # Discover career pages (limited)
            career_pages = []
            search_engines = self.config.get("search_engines", ["duckduckgo"])
            
            for query in queries[:1]:  # Only first query
                print(f"\n🔎 Searching: {query}")
                
                for engine in search_engines[:1]:  # Only first engine
                    try:
                        if engine == "duckduckgo":
                            urls = self.browser_agent.search_duckduckgo(query, max_results=5)  # Only 5 results
                        elif engine == "brave":
                            urls = self.browser_agent.search_brave(query, max_results=5)
                        else:
                            continue
                        
                        # Filter job boards
                        urls = self.search_agent.filter_job_board_urls(urls, self.avoid_job_boards)
                        
                        print(f"  Found {len(urls)} potential pages")
                        
                        # Classify pages (limited)
                        for url in urls[:3]:  # Only first 3 URLs
                            try:
                                print(f"  📄 Analyzing: {url[:60]}...")
                                page_content = self.browser_agent.get_page_content(url)
                                
                                # Truncate content for faster processing
                                page_content = page_content[:3000] if len(page_content) > 3000 else page_content
                                
                                classification = self.page_classifier.classify(page_content, url)
                                
                                if classification["is_career_page"] and classification["confidence"] > 0.6:  # Lower threshold
                                    print(f"    ✓ Career page detected (confidence: {classification['confidence']:.2f})")
                                    career_pages.append({
                                        "url": url,
                                        "content": page_content,
                                        "classification": classification
                                    })
                                else:
                                    print(f"    ✗ Not a career page (confidence: {classification['confidence']:.2f})")
                            except Exception as e:
                                print(f"    ✗ Error analyzing page: {str(e)[:50]}")
                                continue
                    except Exception as e:
                        print(f"  ✗ Error searching {engine}: {str(e)[:50]}")
                        continue
                
                # Stop after first query if we have pages
                if len(career_pages) >= 3:
                    break
            
            print(f"\n✓ Found {len(career_pages)} career pages")
            
            if not career_pages:
                print("⚠️  No career pages found. This might be due to:")
                print("   - Search results not returning career pages")
                print("   - Pages being filtered out")
                print("   - Network/timeout issues")
                return
            
            # Extract jobs from career pages (limited)
            all_jobs = []
            for career_page in career_pages[:2]:  # Only first 2 pages
                try:
                    print(f"\n📋 Extracting jobs from: {career_page['url'][:60]}...")
                    # Truncate content for faster processing
                    content = career_page["content"][:5000] if len(career_page["content"]) > 5000 else career_page["content"]
                    extraction = self.job_extractor.extract_jobs(content, career_page["url"])
                    
                    if extraction.get("jobs"):
                        print(f"  ✓ Found {len(extraction['jobs'])} jobs")
                        all_jobs.extend(extraction["jobs"])
                    else:
                        print(f"  ✗ No jobs found")
                except Exception as e:
                    print(f"  ✗ Error extracting jobs: {str(e)[:50]}")
                    continue
            
            print(f"\n✓ Total jobs found: {len(all_jobs)}")
            
            if not all_jobs:
                print("⚠️  No jobs extracted. This might be due to:")
                print("   - Career pages not having job listings")
                print("   - LLM extraction issues")
                return
            
            # Match jobs with resume (limited)
            print("\n🎯 Matching jobs with resume...")
            matched_jobs = self.job_matcher.filter_jobs(all_jobs[:5])  # Only first 5 jobs
            print(f"✓ {len(matched_jobs)} jobs matched (score >= {self.config.get('min_match_score', 0.7)})")
            
            if not matched_jobs:
                print("⚠️  No jobs matched your resume criteria")
                return
            
            # Apply to jobs (limited)
            applications_today = self.logger.get_application_count_today()
            remaining_slots = self.max_applications_per_day - applications_today
            
            print(f"\n📝 Applying to jobs (remaining slots: {remaining_slots})...")
            
            for i, job in enumerate(matched_jobs[:remaining_slots], 1):
                if applications_today >= self.max_applications_per_day:
                    print(f"\n⚠️  Daily limit reached")
                    break
                
                print(f"\n[{i}/{min(len(matched_jobs), remaining_slots)}] Applying to: {job.get('title')} at {job.get('company', 'Unknown')}")
                
                try:
                    # Generate application content
                    print("  📝 Generating application content...")
                    application_content = self.application_generator.generate_application_content(job)
                    
                    # Apply to job
                    resume_path = self.config.get("resume_path")
                    print("  🌐 Navigating to job page...")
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
                        print(f"  ✓ Application submitted successfully")
                    elif result.get("status") == "skipped":
                        print(f"  ⚠️  Application skipped: {result.get('reason')}")
                    else:
                        print(f"  ✗ Application failed: {result.get('reason')}")
                
                except Exception as e:
                    print(f"  ✗ Error applying to job: {str(e)[:100]}")
                    continue
            
            print(f"\n✅ Session complete!")
            print(f"📊 Applications today: {self.logger.get_application_count_today()}/{self.max_applications_per_day}")
        
        except KeyboardInterrupt:
            print("\n\n⚠️  Interrupted by user")
        except Exception as e:
            print(f"\n❌ Error: {e}")
            import traceback
            traceback.print_exc()
        finally:
            # Stop browser
            print("\n🛑 Stopping browser...")
            try:
                self.browser_agent.stop()
            except:
                pass


def main():
    """Main entry point"""
    try:
        agent = JobApplicationAgent()
        agent.run()
    except KeyboardInterrupt:
        print("\n\n⚠️  Interrupted by user")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()

