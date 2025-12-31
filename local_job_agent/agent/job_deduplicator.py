"""
Job Deduplicator - Prevents applying to the same job multiple times
"""
import hashlib
from typing import List, Dict, Any, Set


class JobDeduplicator:
    """
    Tracks seen jobs using hash-based deduplication
    """
    
    def __init__(self):
        """Initialize deduplicator"""
        self.seen_hashes: Set[str] = set()
    
    def get_job_hash(self, job: Dict[str, Any]) -> str:
        """
        Generate hash for a job
        
        Args:
            job: Job dictionary
            
        Returns:
            Hash string
        """
        # Create hash from company + title + location
        company = job.get("company", "").lower().strip()
        title = job.get("title", "").lower().strip()
        location = job.get("location", "").lower().strip()
        
        hash_string = f"{company}|{title}|{location}"
        return hashlib.md5(hash_string.encode()).hexdigest()
    
    def is_duplicate(self, job: Dict[str, Any]) -> bool:
        """
        Check if job is a duplicate
        
        Args:
            job: Job dictionary
            
        Returns:
            True if duplicate
        """
        job_hash = self.get_job_hash(job)
        return job_hash in self.seen_hashes
    
    def mark_seen(self, job: Dict[str, Any]):
        """
        Mark job as seen
        
        Args:
            job: Job dictionary
        """
        job_hash = self.get_job_hash(job)
        self.seen_hashes.add(job_hash)
    
    def filter_duplicates(self, jobs: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Filter out duplicate jobs
        
        Args:
            jobs: List of job dictionaries
            
        Returns:
            Filtered list without duplicates
        """
        unique_jobs = []
        for job in jobs:
            if not self.is_duplicate(job):
                self.mark_seen(job)
                unique_jobs.append(job)
        return unique_jobs

