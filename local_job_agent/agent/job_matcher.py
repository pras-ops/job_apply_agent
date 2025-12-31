"""
Job Matcher - Matches jobs with resume and calculates match scores
"""
from typing import Dict, Any, List
from agent.ollama_client import OllamaClient


class JobMatcher:
    """
    Matches job postings with resume and calculates relevance scores
    """
    
    def __init__(self, ollama_client: OllamaClient, resume_data: Dict[str, Any], min_match_score: float = 0.7, model: str = "llama3.2:3b"):
        """
        Initialize job matcher
        
        Args:
            ollama_client: Ollama client instance
            resume_data: Parsed resume data
            min_match_score: Minimum match score to consider applying
            model: Model to use for matching
        """
        self.ollama_client = ollama_client
        self.resume_data = resume_data
        self.min_match_score = min_match_score
        self.model = model
    
    def calculate_match_score(self, job: Dict[str, Any]) -> Dict[str, Any]:
        """
        Calculate match score between job and resume
        
        Args:
            job: Job dictionary with title, description, etc.
            
        Returns:
            Dictionary with match results:
            {
                "match_score": float,
                "decision": "apply" | "skip",
                "reasoning": str,
                "matched_skills": List[str],
                "missing_skills": List[str]
            }
        """
        job_title = job.get("title", "")
        job_description = job.get("description", "")
        job_location = job.get("location", "")
        
        resume_skills = self.resume_data.get("skills", [])
        resume_experience = self.resume_data.get("experience_years", 0)
        resume_summary = self.resume_data.get("summary", "")
        
        system_prompt = """You are an expert Job Matcher. Analyze the alignment between a job posting and a candidate's resume.
Your output must be EXCLUSIVELY a JSON object. No preamble, no postamble, no markdown blocks.

JSON Structure:
{
  "match_score": 0.85,
  "decision": "apply",
  "reasoning": "Brief explanation...",
  "matched_skills": ["Python", "SQL"],
  "missing_skills": ["AWS", "Docker"]
}"""
        
        # Truncate for faster processing
        job_desc = job_description[:1000] if job_description else ""
        summary = resume_summary[:300] if resume_summary else ""
        
        prompt = f"""Target Job: {job_title} at {job.get('company', 'Unknown Company')}
        Job Description: {job_desc}

        Candidate Profile:
        - Skills: {', '.join(resume_skills)}
        - Experience: {resume_experience} years
        - Summary: {summary}

        Perform a deep match analysis and return ONLY the JSON result."""
        
        try:
            result = self.ollama_client.invoke_json(prompt, model=self.model, system_prompt=system_prompt, verbose=True)
            
            match_score = float(result.get("match_score", 0.0))
            decision = "apply" if match_score >= self.min_match_score else "skip"
            
            return {
                "match_score": match_score,
                "decision": decision,
                "reasoning": result.get("reasoning", ""),
                "matched_skills": result.get("matched_skills", []),
                "missing_skills": result.get("missing_skills", [])
            }
        except Exception as e:
            error_msg = str(e)
            print(f"         ⚠️  LLM matching failed: {error_msg[:80]}")
            if "JSON" in error_msg or "Expecting value" in error_msg:
                print(f"         ℹ️  JSON parsing error - using fallback matching")
            
            # Fallback: simple keyword matching
            job_text = f"{job_title} {job_description}".lower()
            matched_skills = [skill for skill in resume_skills if skill.lower() in job_text]
            match_score = min(len(matched_skills) / max(len(resume_skills), 1), 1.0) * 0.8
            
            print(f"         🔄 Fallback: {len(matched_skills)} skills matched, score: {match_score:.2f}")
            
            return {
                "match_score": match_score,
                "decision": "apply" if match_score >= self.min_match_score else "skip",
                "reasoning": f"Fallback matching: {len(matched_skills)} skills matched",
                "matched_skills": matched_skills,
                "missing_skills": []
            }
    
    def match(self, job: Dict[str, Any]) -> Dict[str, Any]:
        """
        Match a single job with resume (alias for calculate_match_score)
        
        Args:
            job: Job dictionary with title, description, etc.
            
        Returns:
            Dictionary with match results
        """
        return self.calculate_match_score(job)
    
    def filter_jobs(self, jobs: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Filter jobs based on match scores
        
        Args:
            jobs: List of job dictionaries
            
        Returns:
            List of jobs that meet the minimum match score
        """
        matched_jobs = []
        for job in jobs:
            match_result = self.calculate_match_score(job)
            job["match_result"] = match_result
            
            if match_result["decision"] == "apply":
                matched_jobs.append(job)
        
        return matched_jobs

