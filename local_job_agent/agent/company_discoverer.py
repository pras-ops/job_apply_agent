"""
Company Discoverer - Generates list of companies for targeted search
"""
from typing import List, Dict, Any
from agent.ollama_client import OllamaClient


class CompanyDiscoverer:
    """
    Discovers companies that match job criteria using LLM
    """
    
    def __init__(self, ollama_client: OllamaClient, model: str = "llama3.2:3b"):
        """
        Initialize company discoverer
        
        Args:
            ollama_client: Ollama client instance
            model: Model to use
        """
        self.ollama_client = ollama_client
        self.model = model
    
    def discover_companies(self, job_titles: List[str], locations: List[str], max_companies: int = 20) -> List[Dict[str, Any]]:
        """
        Discover companies that match the job criteria
        
        Args:
            job_titles: List of job titles to search for
            locations: List of locations (Bangalore, Hyderabad, Chennai, Remote)
            max_companies: Maximum number of companies to discover
            
        Returns:
            List of company dictionaries with name and location
        """
        system_prompt = """You are a company discoverer. Generate a list of real companies that hire for specific roles in specific locations.
Return a JSON array of companies, each with:
- name: company name
- location: one of the provided locations
- website: company website domain (optional)

Focus on well-known tech companies, startups, and companies that actively hire for these roles.
Include companies from Bangalore, Hyderabad, Chennai, and remote-first companies."""
        
        locations_str = ", ".join(locations)
        job_titles_str = ", ".join(job_titles)
        
        prompt = f"""Generate a list of {max_companies} companies that hire for these roles:
Job Titles: {job_titles_str}
Locations: {locations_str}

Focus on:
- Tech companies in Bangalore, Hyderabad, Chennai
- Remote-first companies
- Companies known for hiring {job_titles_str}

Return JSON array of companies with name, location, and optional website domain.
Example format:
[
  {{"name": "Infosys", "location": "Bangalore", "website": "infosys.com"}},
  {{"name": "Microsoft", "location": "Remote", "website": "microsoft.com"}}
]"""
        
        try:
            result = self.ollama_client.invoke_json(prompt, model=self.model, system_prompt=system_prompt)
            
            # Handle both array and object with companies key
            if isinstance(result, list):
                companies = result
            elif isinstance(result, dict) and "companies" in result:
                companies = result["companies"]
            else:
                companies = []
            
            # Ensure each company has required fields
            validated_companies = []
            for company in companies[:max_companies]:
                if isinstance(company, dict) and "name" in company:
                    validated_companies.append({
                        "name": company.get("name", ""),
                        "location": company.get("location", locations[0] if locations else "Remote"),
                        "website": company.get("website", "")
                    })
            
            return validated_companies
        except Exception as e:
            # Fallback: return some well-known companies
            fallback_companies = []
            for location in locations[:3]:
                if "bangalore" in location.lower() or "bengaluru" in location.lower():
                    fallback_companies.extend([
                        {"name": "Infosys", "location": "Bangalore", "website": "infosys.com"},
                        {"name": "Wipro", "location": "Bangalore", "website": "wipro.com"},
                        {"name": "TCS", "location": "Bangalore", "website": "tcs.com"},
                    ])
                elif "hyderabad" in location.lower():
                    fallback_companies.extend([
                        {"name": "Microsoft", "location": "Hyderabad", "website": "microsoft.com"},
                        {"name": "Amazon", "location": "Hyderabad", "website": "amazon.com"},
                    ])
                elif "chennai" in location.lower():
                    fallback_companies.extend([
                        {"name": "Cognizant", "location": "Chennai", "website": "cognizant.com"},
                    ])
            
            if "remote" in [loc.lower() for loc in locations]:
                fallback_companies.extend([
                    {"name": "GitHub", "location": "Remote", "website": "github.com"},
                    {"name": "GitLab", "location": "Remote", "website": "gitlab.com"},
                    {"name": "Stripe", "location": "Remote", "website": "stripe.com"},
                ])
            
            return fallback_companies[:max_companies]

