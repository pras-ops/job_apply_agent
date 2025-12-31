"""
Page Ownership Classifier - Determines if page is company-owned (Layer 3)
"""
from typing import Dict, Any
from agent.ollama_client import OllamaClient


class PageOwnershipClassifier:
    """
    Classifies if a page is owned by a company hiring for itself (Layer 3 filtering)
    """
    
    def __init__(self, ollama_client: OllamaClient, model: str = "llama3.2:3b"):
        """
        Initialize page ownership classifier
        
        Args:
            ollama_client: Ollama client instance
            model: Model to use
        """
        self.ollama_client = ollama_client
        self.model = model
    
    def classify(self, page_content: str, url: str) -> Dict[str, Any]:
        """
        Classify if page is company-owned
        
        Args:
            page_content: Text content of the page
            url: URL of the page
            
        Returns:
            Dictionary with classification:
            {
                "is_company_owned": bool,
                "confidence": float,
                "signals": List[str],
                "reasoning": str
            }
        """
        system_prompt = """You are a page ownership classifier. Analyze if this is a SINGLE company hiring on its OWN career page.

You must answer STRICTLY in JSON.

Return confidence 0 if any job board UI, login required, or multi-company listings exist.

Look for signals like:
- "About Us" section
- "/careers" or "/jobs" on same domain
- "Join our team", "Apply here", "We're hiring"
- Single company name consistently
- Company-specific branding

Return confidence 0 if you see:
- Multiple company listings
- Job board UI elements
- Login required prompts
- Generic job search functionality
- Aggregator platform branding

Return JSON with:
- is_company_owned: boolean (true|false)
- confidence: float 0.0-1.0 (must be >= 0.7 for true)
- reasoning: brief explanation"""
        
        # Use shorter content for faster processing
        content_preview = page_content[:1500] if len(page_content) > 1500 else page_content
        
        prompt = f"""Analyze this page content and decide if it's a SINGLE company hiring on its OWN career page.

URL: {url}

Page Content:
{content_preview}

Return confidence 0 if any job board UI, login required, or multi-company listings exist.

Look for signals like:
- "About Us" section
- "/careers" or "/jobs" on same domain
- "Join our team", "Apply here", "We're hiring"
- Single company name consistently
- Company-specific branding

Output JSON: {{"is_company_owned": true/false, "confidence": 0.0-1.0, "reasoning": "explanation"}}"""
        
        try:
            result = self.ollama_client.invoke_json(prompt, model=self.model, system_prompt=system_prompt)
            
            # FIX 5: Support both old and new field names
            company_owned = result.get("company_owned", result.get("is_company_owned", False))
            confidence = float(result.get("confidence", 0.0))
            reason = result.get("reason", result.get("reasoning", ""))
            
            return {
                "is_company_owned": company_owned,
                "company_owned": company_owned,  # Support both
                "confidence": confidence,
                "signals": result.get("signals", []),
                "reasoning": reason,
                "reason": reason  # Support both
            }
        except Exception as e:
            # Fallback: basic heuristics
            content_lower = page_content.lower()
            signals = []
            
            # Positive signals
            if "about us" in content_lower or "about our" in content_lower:
                signals.append("About section found")
            if "join our team" in content_lower or "work with us" in content_lower:
                signals.append("Company hiring language")
            if url.count('/') <= 4:  # Simple URL structure
                signals.append("Simple URL structure")
            
            # Negative signals
            if "search jobs" in content_lower or "browse jobs" in content_lower:
                signals.append("Job board language detected")
            
            confidence = min(len([s for s in signals if "About" in s or "hiring" in s]) * 0.3, 0.8) if signals else 0.2
            
            return {
                "is_company_owned": confidence > 0.5,
                "confidence": confidence,
                "signals": signals,
                "reasoning": f"Fallback classification: {len(signals)} signals"
            }

