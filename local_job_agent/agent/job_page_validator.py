"""
Job Page Validator - Validates if page is actually a job posting with apply action
"""
from typing import Dict, Any
from agent.ollama_client import OllamaClient


class JobPageValidator:
    """
    Validates if a page is a job posting with apply action
    """
    
    def __init__(self, ollama_client: OllamaClient, model: str = "llama3.2:3b"):
        """
        Initialize job page validator
        
        Args:
            ollama_client: Ollama client instance
            model: Model to use
        """
        self.ollama_client = ollama_client
        self.model = model
    
    def validate(self, page_content: str, url: str) -> Dict[str, Any]:
        """
        Validate if page is a job posting with apply action
        
        Args:
            page_content: Text content of the page
            url: URL of the page
            
        Returns:
            Dictionary with validation:
            {
                "is_job_posting": bool,
                "has_apply_action": bool,
                "confidence": float,
                "reasoning": str
            }
        """
        system_prompt = """You are a job page validator. Determine if a web page is actually a job posting with an apply action.

A valid job posting has:
- Specific job title
- Job description/requirements
- Location information
- Clear apply button/link
- Application instructions

Return JSON with:
- is_job_posting: boolean
- has_apply_action: boolean
- confidence: float 0.0-1.0
- reasoning: brief explanation"""
        
        # Use shorter content for faster processing
        content_preview = page_content[:2000] if len(page_content) > 2000 else page_content
        
        prompt = f"""Validate if this page is a job posting with apply action:

URL: {url}

Page Content:
{content_preview}

Is this a job posting? Does it have an apply action? Return JSON."""
        
        try:
            result = self.ollama_client.invoke_json(prompt, model=self.model, system_prompt=system_prompt)
            
            return {
                "is_job_posting": result.get("is_job_posting", False),
                "has_apply_action": result.get("has_apply_action", False),
                "confidence": float(result.get("confidence", 0.0)),
                "reasoning": result.get("reasoning", "")
            }
        except Exception as e:
            # Fallback: basic checks
            content_lower = page_content.lower()
            has_apply = any(phrase in content_lower for phrase in ["apply", "apply now", "submit application", "apply for this"])
            has_job_info = any(phrase in content_lower for phrase in ["job description", "requirements", "qualifications", "responsibilities"])
            
            confidence = 0.6 if (has_apply and has_job_info) else 0.3
            
            return {
                "is_job_posting": has_job_info,
                "has_apply_action": has_apply,
                "confidence": confidence,
                "reasoning": f"Fallback: apply={has_apply}, job_info={has_job_info}"
            }

