"""
Scoring Agent - Evaluates job relevance against resume
"""
import json
import logging
from typing import Dict, Any
from agent.ollama_client import OllamaClient

logger = logging.getLogger(__name__)

class ScoringAgent:
    """
    Scores jobs based on relevance to resume using LLM
    """
    
    def __init__(self, ollama_client: OllamaClient, model: str, config: Dict[str, Any]):
        """
        Initialize Scoring Agent
        
        Args:
            ollama_client: Ollama client instance
            model: Model to use for scoring (should be fast/smart, e.g. deepseek-r1:1.5b)
            config: Configuration dictionary
        """
        self.ollama_client = ollama_client
        self.model = model
        self.config = config
        self.resume_data = config.get("resume_data", {})
        self.min_score = config.get("min_match_score", 0.7) * 100 # Convert to 0-100
        
    async def score_job(self, job_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Score a job description against resume
        
        Args:
            job_data: Dictionary containing job details (title, description, etc.)
            
        Returns:
            Dictionary with score (0-100) and reasoning
        """
        job_title = job_data.get("title", "Unknown Role")
        job_description = job_data.get("description", "")[:2000] # Truncate for speed
        
        # Prepare scoring prompt
        prompt = f"""Evaluate this job against the candidate's profile.
        
Candidate Profile:
Skills: {self.resume_data.get('skills', [])}
Experience: {self.resume_data.get('experience', [])} 

Job Details:
Title: {job_title}
Description: {job_description}

Task: Score relevance from 0 to 100.
- 90-100: Perfect match (Skills & Experience align perfectly)
- 70-89: Good match (Most skills match, experience fits)
- 50-69: Weak match (Some skills match, title fits)
- 0-49: Irrelevant

Output JSON ONLY:
{{
  "score": 85,
  "reasoning": "Candidate knows React and Python which are required..."
}}
"""
        
        try:
            import time
            print(f"      🔄 Scoring job: {job_title}...")
            print(f"      ⏳ Calling LLM for scoring (this may take 10-30 seconds)...")
            score_start = time.time()
            
            # Use invoke_json (synchronous method)
            response = self.ollama_client.invoke_json(
                prompt=prompt,
                model=self.model,
                system_prompt="You are a strict technical recruiter. Output valid JSON only.",
                verbose=True
            )
            
            score_time = time.time() - score_start
            print(f"      ✓ Scoring completed in {score_time:.1f}s")
            
            score = response.get("score", 0)
            reasoning = response.get("reasoning", "No reasoning provided")
            
            result = {
                "score": score,
                "reasoning": reasoning,
                "is_qualified": score >= self.min_score
            }
            return result
            
        except Exception as e:
            logger.error(f"Scoring failed for {job_title}: {e}")
            return {
                "score": 0,
                "reasoning": f"Scoring error: {str(e)}",
                "is_qualified": False
            }
