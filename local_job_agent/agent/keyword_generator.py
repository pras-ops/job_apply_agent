"""
Keyword Generator - Generates job search keywords from resume analysis
"""
from typing import Dict, Any, List, Optional
import json

class KeywordGenerator:
    """
    Generates job search keywords from resume
    """
    
    def __init__(self, ollama_client):
        """
        Initialize keyword generator
        
        Args:
            ollama_client: Ollama client instance
        """
        self.ollama_client = ollama_client
        
    def generate_keywords(self, resume_data: Dict[str, Any], 
                          config_titles: List[str] = None) -> List[str]:
        """
        Generate job titles/keywords from resume
        
        Args:
            resume_data: Parsed resume data
            config_titles: User provided titles from config
            
        Returns:
            List of job titles and keywords
        """
        system_prompt = """You are a career advisor. Based on a candidate's resume, 
        generate 5-10 relevant job titles and keywords they should search for.
        
        Consider:
        - Their skills and technologies
        - Their work experience
        - Their education
        - Industry trends
        
        Return JSON with:
        - job_titles: array of specific job titles (e.g., "Frontend Developer", "React Engineer")
        - keywords: array of search keywords (e.g., "React", "TypeScript", "UI/UX")
        - seniority_levels: array of appropriate levels (e.g., "Senior", "Mid-level")
        """
        
        prompt = f"""Generate job search keywords for this candidate:
        
        Skills: {resume_data.get('skills', [])}
        Experience: {resume_data.get('experience_years', 0)} years
        Work History: {resume_data.get('work_experience', [])}
        Education: {resume_data.get('education', [])}
        
        Generate relevant job titles and keywords."""
        
        print("   🤖 Analyzing resume for relevant job titles...")
        try:
            result = self.ollama_client.invoke_json(prompt, system_prompt=system_prompt, verbose=True)
            
            # Extract generated titles
            generated_titles = result.get("job_titles", [])
            
            # Combine with config titles
            all_titles = list(config_titles) if config_titles else []
            all_titles.extend(generated_titles)
            
            # Remove duplicates, keep order
            seen = set()
            unique_titles = []
            for title in all_titles:
                if title.lower() not in seen:
                    unique_titles.append(title)
                    seen.add(title.lower())
            
            return unique_titles
            
        except Exception as e:
            print(f"   ⚠️  Keyword generation failed: {e}")
            return config_titles or []
