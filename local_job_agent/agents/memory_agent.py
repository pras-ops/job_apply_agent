"""
Memory Agent - Logs applications and maintains knowledge store
"""
from typing import Dict, Any, List
from agent.logger import ApplicationLogger
from agent.llm_decision_tracker import LLMDecisionTracker


class MemoryAgent:
    """
    Autonomous memory agent that maintains knowledge and logs
    
    Responsibilities:
    - Log all applications
    - Track applied jobs
    - Store failed/skipped pages
    - Maintain decision history
    - Provide statistics
    """
    
    def __init__(self, log_format: str = "json", database_path: str = None):
        """
        Initialize memory agent
        
        Args:
            log_format: Log format ("json" or "sqlite")
            database_path: Path to SQLite database (if using sqlite)
        """
        self.logger = ApplicationLogger(log_format, database_path)
        self.decision_tracker = LLMDecisionTracker()
        
        # Knowledge store
        self.applied_jobs = set()
        self.failed_pages = []
        self.skipped_pages = []
        
        # Load history
        self._load_history()
    
    def _load_history(self):
        """Load history from logger to prevent duplicates"""
        try:
            applications = self.logger.get_all_applications()
            count = 0
            for app in applications:
                url = app.get("job_url")
                if url:
                    self.applied_jobs.add(url)
                    count += 1
            if count > 0:
                print(f"   💾 Loaded {count} previously processed jobs from history")
        except Exception as e:
            print(f"   ⚠️  Could not load history: {e}")
    
    def log_application(self, application_data: Dict[str, Any]):
        """
        Log an application
        
        Args:
            application_data: Application data dictionary
        """
        self.logger.log_application(application_data)
        
        # Track applied jobs
        if application_data.get("status") == "submitted":
            job_url = application_data.get("job_url", "")
            if job_url:
                self.applied_jobs.add(job_url)
    
    def get_application_count_today(self) -> int:
        """
        Get count of applications submitted today
        
        Returns:
            Number of applications submitted today
        """
        return self.logger.get_application_count_today()
    
    def get_applications_today(self) -> List[Dict[str, Any]]:
        """
        Get all applications submitted today
        
        Returns:
            List of application dictionaries
        """
        return self.logger.get_applications_today()
    
    def record_failed_page(self, url: str, reason: str):
        """
        Record a failed page
        
        Args:
            url: URL that failed
            reason: Reason for failure
        """
        self.failed_pages.append({
            "url": url,
            "reason": reason,
            "timestamp": ""
        })
    
    def record_skipped_page(self, url: str, reason: str):
        """
        Record a skipped page
        
        Args:
            url: URL that was skipped
            reason: Reason for skipping
        """
        self.skipped_pages.append({
            "url": url,
            "reason": reason,
            "timestamp": ""
        })
    
    def has_applied_to(self, job_url: str) -> bool:
        """
        Check if already applied to a job
        
        Args:
            job_url: Job URL to check
            
        Returns:
            True if already applied, False otherwise
        """
        return job_url in self.applied_jobs
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        Get memory statistics
        
        Returns:
            Statistics dictionary
        """
        return {
            "applications_today": self.get_application_count_today(),
            "applied_jobs_count": len(self.applied_jobs),
            "failed_pages_count": len(self.failed_pages),
            "skipped_pages_count": len(self.skipped_pages),
            "llm_decisions": self.decision_tracker.get_statistics()
        }

