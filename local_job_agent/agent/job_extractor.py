"""
Job Extractor - Uses LLM to extract job listings from career pages
"""
from typing import List, Dict, Any
from agent.ollama_client import OllamaClient


class JobExtractor:
    """
    Extracts job listings from career pages using LLM reasoning
    """
    
    def __init__(self, ollama_client: OllamaClient, model: str = "llama3.2:3b"):
        """
        Initialize job extractor
        
        Args:
            ollama_client: Ollama client instance
            model: Model to use for extraction
        """
        self.ollama_client = ollama_client
        self.model = model
    
    def extract(self, page_content: str, url: str) -> List[Dict[str, Any]]:
        """
        Extract jobs (alias for extract_jobs for compatibility)
        
        Returns:
            List of job dictionaries
        """
        result = self.extract_jobs(page_content, url)
        return result.get("jobs", [])
    
    def extract_jobs(self, page_content: str, url: str) -> Dict[str, Any]:
        """
        Extract job listings from a career page
        
        Args:
            page_content: Text content of the page
            url: URL of the career page
            
        Returns:
            Dictionary with extraction results:
            {
                "company": str,
                "career_page_url": str,
                "jobs": [
                    {
                        "title": str,
                        "location": str,
                        "url": str,
                        "description": str (optional)
                    }
                ]
            }
        """
        system_prompt = """You are a job listing extractor.
CRITICAL: You MUST return ONLY valid JSON. No preamble, no markdown, no thinking tags.

Extract job postings from a page into a JSON object:
{
  "company": "string",
  "jobs": [
    {"title": "string", "company": "string", "location": "string", "url": "string", "description": "string", "salary": "string"}
  ],
  "hr_contact": "string",
  "hiring_manager": "string",
  "requirements": ["skill1", "skill2"]
}

If a job URL is relative, make it absolute using the career_page_url.
Return ONLY the JSON object."""
        
        # Truncate content if too long (keep first 3000 chars for faster processing)
        content_preview = page_content[:3000] if len(page_content) > 3000 else page_content
        
        prompt = f"""Extract all job listings from this career page.

URL: {url}

Page Content:
{content_preview}

Extract all job postings and return as JSON."""
        
        try:
            result = self.ollama_client.invoke_json(prompt, model=self.model, system_prompt=system_prompt)
            
            # Ensure structure
            if "jobs" not in result:
                result["jobs"] = []
            
            # Normalize job URLs
            for job in result.get("jobs", []):
                if "url" in job and job["url"]:
                    if not job["url"].startswith("http"):
                        # Make relative URL absolute
                        base_url = url.rstrip("/")
                        job_url = job["url"].lstrip("/")
                        job["url"] = f"{base_url}/{job_url}"
            
            result["career_page_url"] = url
            return result
        except Exception as e:
            # Return empty result on error
            return {
                "company": "",
                "career_page_url": url,
                "jobs": []
            }

