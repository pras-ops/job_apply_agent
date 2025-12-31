"""
Match Agent - Matches jobs to resume and scores them
"""
from typing import Dict, Any, List
from agent.ollama_client import OllamaClient
from agent.job_matcher import JobMatcher


class MatchAgent:
    """
    Autonomous match agent that scores jobs against resume
    
    Responsibilities:
    - Score jobs based on resume match
    - Filter jobs below threshold
    - Return matched jobs with scores
    """
    
    def __init__(self, ollama_client: OllamaClient, resume_data: Dict[str, Any], min_match_score: float = 0.7, model: str = "llama3.2:3b"):
        """
        Initialize match agent
        
        Args:
            ollama_client: Ollama client instance
            resume_data: Parsed resume data
            min_match_score: Minimum match score threshold
            model: Model to use for matching
        """
        self.ollama_client = ollama_client
        self.job_matcher = JobMatcher(ollama_client, resume_data, min_match_score, model=model)
        self.min_match_score = min_match_score
    
    def match_jobs(self, jobs: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Match jobs to resume and return only matched jobs
        
        Args:
            jobs: List of job dictionaries
            
        Returns:
            List of matched jobs with match scores
        """
        import time
        
        matched_jobs = []
        total_jobs = len(jobs)
        
        if total_jobs == 0:
            print("      ⚠️  No jobs to match")
            return matched_jobs
        
        print(f"      📊 Matching {total_jobs} job(s) against resume...")
        print(f"      Minimum match score: {self.min_match_score}")
        
        start_time = time.time()
        
        for idx, job in enumerate(jobs, 1):
            job_title = job.get("title", "Unknown")
            company = job.get("company", "Unknown")
            
            try:
                print(f"      [{idx}/{total_jobs}] Matching: {job_title} at {company}...")
                match_start = time.time()
                
                match_result = self.job_matcher.match(job)
                match_score = match_result.get("match_score", 0.0)
                
                match_time = time.time() - match_start
                
                if match_score >= self.min_match_score:
                    job["match_score"] = match_score
                    job["match_result"] = match_result
                    matched_jobs.append(job)
                    print(f"         ✓ Match score: {match_score:.2f} (≥{self.min_match_score}) - {match_time:.1f}s")
                else:
                    print(f"         ✗ Match score: {match_score:.2f} (<{self.min_match_score}) - {match_time:.1f}s")
            
            except Exception as e:
                error_msg = str(e)
                print(f"         ✗ Matching error: {error_msg[:80]}")
                if "JSON" in error_msg or "Expecting value" in error_msg:
                    print(f"         ℹ️  This is a JSON parsing error - LLM response may be malformed")
                continue
        
        total_time = time.time() - start_time
        print(f"      ✅ Matched {len(matched_jobs)}/{total_jobs} jobs in {total_time:.1f}s")
        
        return matched_jobs

