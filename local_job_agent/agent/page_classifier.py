"""
Page Classifier - Uses LLM to determine if a page is a career page
"""
from typing import Dict, Any
from agent.ollama_client import OllamaClient


class PageClassifier:
    """
    Classifies web pages as career pages using LLM reasoning
    """
    
    def __init__(self, ollama_client: OllamaClient, model: str = "llama3.2:3b"):
        """
        Initialize page classifier
        
        Args:
            ollama_client: Ollama client instance
            model: Model to use for classification
        """
        self.ollama_client = ollama_client
        self.model = model
    
    def classify(self, page_content: str, url: str) -> Dict[str, Any]:
        """
        Classify if a page is a career page
        
        Args:
            page_content: Text content of the page
            url: URL of the page
            
        Returns:
            Dictionary with classification results:
            {
                "is_career_page": bool,
                "confidence": float,
                "signals": List[str],
                "reasoning": str
            }
        """
        system_prompt = """You are a web page classifier. Your task is to determine if a web page is a company career page.
A career page typically contains:
- Job listings or job postings
- "Apply" or "Apply Now" buttons
- Role titles and descriptions
- Company hiring information
- Career-related navigation or sections

Return your analysis as JSON with:
- is_career_page: boolean
- confidence: float between 0.0 and 1.0
- signals: list of strings indicating why it is/isn't a career page
- reasoning: brief explanation"""
        
        # Truncate content if too long (keep first 1500 chars for faster processing)
        content_preview = page_content[:1500] if len(page_content) > 1500 else page_content
        
        prompt = f"""Analyze this web page and determine if it's a company career page.

URL: {url}

Page Content:
{content_preview}

Is this a career page? Analyze the content and return JSON with your classification."""
        
        try:
            result = self.ollama_client.invoke_json(prompt, model=self.model, system_prompt=system_prompt)
            
            # Ensure required fields exist
            return {
                "is_career_page": result.get("is_career_page", False),
                "confidence": float(result.get("confidence", 0.0)),
                "signals": result.get("signals", []),
                "reasoning": result.get("reasoning", "")
            }
        except Exception as e:
            # Fallback: basic heuristic
            content_lower = page_content.lower()
            signals = []
            if "career" in content_lower or "job" in content_lower:
                signals.append("Contains career/job keywords")
            if "apply" in content_lower:
                signals.append("Contains apply button/text")
            if "position" in content_lower or "opening" in content_lower:
                signals.append("Contains position/opening references")
            
            confidence = min(len(signals) * 0.3, 0.9) if signals else 0.1
            
            return {
                "is_career_page": confidence > 0.5,
                "confidence": confidence,
                "signals": signals,
                "reasoning": f"Fallback classification due to error: {str(e)}"
            }

