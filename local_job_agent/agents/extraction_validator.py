"""
Extraction Validator - Validates job extraction quality
"""
from typing import Dict, Any, List
from agent.ollama_client import OllamaClient

class ExtractionValidator:
    """
    Validates quality of extracted job data
    """
    
    def __init__(self, ollama_client: OllamaClient, model: str = "deepseek-r1:1.5b"):
        """
        Initialize extraction validator
        
        Args:
            ollama_client: Ollama client instance
            model: Model to use for validation
        """
        self.ollama_client = ollama_client
        self.model = model
    
    def validate_job_extraction(self, job: Dict[str, Any], page_content_preview: str = "") -> Dict[str, Any]:
        """
        Validate extracted job data
        
        Args:
            job: Extracted job dictionary
            page_content_preview: Preview of page content (optional)
        
        Returns:
            Validation result with quality score and issues
        """
        issues = []
        score = 100
        
        # Check required fields
        if not job.get("title") or not job.get("title", "").strip():
            issues.append("Missing job title")
            score -= 30
        
        if not job.get("url") or not job.get("url", "").strip():
            issues.append("Missing job URL")
            score -= 20
        elif not job.get("url", "").startswith("http"):
            issues.append("Invalid URL format")
            score -= 15
        
        if not job.get("company") or not job.get("company", "").strip():
            issues.append("Missing company name")
            score -= 15
        
        if not job.get("location") or not job.get("location", "").strip():
            issues.append("Missing location")
            score -= 10
        
        # Check for suspicious data (location in company field, etc.)
        company = job.get("company", "").lower()
        if any(word in company for word in ["india", "bangalore", "hyderabad", "chennai", "mumbai"]):
            if "ltd" not in company and "inc" not in company and "technologies" not in company:
                issues.append("Possible location in company field")
                score -= 10
        
        # Use LLM validation if issues found
        if issues and page_content_preview:
            llm_validation = self._llm_validate(job, page_content_preview, issues)
            if llm_validation:
                issues.extend(llm_validation.get("additional_issues", []))
                score = min(score, llm_validation.get("suggested_score", score))
        
        return {
            "valid": score >= 70,
            "score": max(0, score),
            "issues": issues,
            "suggestions": self._get_suggestions(issues)
        }
    
    def _llm_validate(self, job: Dict[str, Any], page_content: str, existing_issues: List[str]) -> Dict[str, Any]:
        """
        Use LLM to validate job extraction
        
        Args:
            job: Extracted job data
            page_content: Page content preview
            existing_issues: Already identified issues
        
        Returns:
            LLM validation result
        """
        try:
            system_prompt = """You are a job extraction validator. Analyze extracted job data and identify issues or missing information."""
            
            prompt = f"""Validate this extracted job data:

EXTRACTED JOB:
Title: {job.get('title', 'N/A')}
Company: {job.get('company', 'N/A')}
Location: {job.get('location', 'N/A')}
URL: {job.get('url', 'N/A')}
Description: {job.get('description', 'N/A')[:200]}

PAGE CONTENT PREVIEW:
{page_content[:500]}

EXISTING ISSUES: {', '.join(existing_issues) if existing_issues else 'None'}

Identify any additional issues or missing information. Return JSON with:
{{"additional_issues": ["issue1", "issue2"], "suggested_score": 85}}"""
            
            result = self.ollama_client.invoke_json(
                prompt,
                model=self.model,
                system_prompt=system_prompt
            )
            
            return result if result else {}
        except Exception as e:
            print(f"      ⚠️  LLM validation failed: {e}")
            return {}
    
    def _get_suggestions(self, issues: List[str]) -> List[str]:
        """
        Get suggestions for fixing issues
        
        Args:
            issues: List of identified issues
        
        Returns:
            List of suggestions
        """
        suggestions = []
        
        if "Missing job title" in issues:
            suggestions.append("Extract job title from page headings or job listing card")
        
        if "Missing company name" in issues:
            suggestions.append("Extract company name from URL domain or page metadata")
        
        if "Missing job URL" in issues:
            suggestions.append("Use page URL or construct from job ID and base URL")
        
        if "Invalid URL format" in issues:
            suggestions.append("Ensure URL starts with http:// or https://")
        
        if "Possible location in company field" in issues:
            suggestions.append("Check if location data was mistakenly extracted as company")
        
        return suggestions
    
    def validate_batch(self, jobs: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Validate multiple jobs
        
        Args:
            jobs: List of extracted jobs
        
        Returns:
            Batch validation results
        """
        results = []
        valid_count = 0
        total_score = 0
        
        for job in jobs:
            validation = self.validate_job_extraction(job)
            results.append({
                "job": job.get("title", "Unknown"),
                "validation": validation
            })
            
            if validation["valid"]:
                valid_count += 1
            total_score += validation["score"]
        
        avg_score = total_score / len(jobs) if jobs else 0
        
        return {
            "total_jobs": len(jobs),
            "valid_jobs": valid_count,
            "invalid_jobs": len(jobs) - valid_count,
            "average_score": avg_score,
            "results": results
        }

