"""
Search Agent - Discovers job pages from seed list and job boards (LinkedIn, Naukri)
"""
import json
import random
from typing import Dict, Any, List

from agent.ollama_client import OllamaClient
from agents.job_board_searcher import JobBoardSearcher


class SearchAgent:
    """
    Autonomous search agent that discovers job pages from seed list and job boards
    
    Responsibilities:
    - Load seed list of company URLs
    - Generate LinkedIn and Naukri search URLs
    - Return candidate URLs
    """
    
    def __init__(self, ollama_client: OllamaClient, model: str, config: Dict[str, Any]):
        """
        Initialize search agent
        
        Args:
            ollama_client: Ollama client instance (not used, kept for compatibility)
            model: Model (not used, kept for compatibility)
            config: Configuration dictionary
        """
        self.ollama_client = ollama_client
        self.config = config
        self.job_board_searcher = JobBoardSearcher()
        
        # Load seed list
        self.seed_urls = []
        self._load_seed_list()
    
    def _load_seed_list(self):
        """Load seed list of company career pages"""
        try:
            seed_path = self.config.get("seed_list_path", "./seed_companies.json")
            with open(seed_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                self.seed_urls = [item["url"] for item in data.get("career_pages", [])]
                
                # Reshuffle seed list to ensure variety in discovery
                random.shuffle(self.seed_urls)
                
            print(f"   ✓ Loaded and reshuffled {len(self.seed_urls)} URLs from seed list")
        except Exception as e:
            print(f"   ⚠️  Could not load seed list: {e}")
            self.seed_urls = []
    
    async def discover_urls(self, job_titles: List[str], locations: List[str], 
                          include_job_boards: bool = True) -> List[str]:
        """
        Discover candidate URLs from seed list and job boards (LinkedIn, Naukri)
        
        Args:
            job_titles: List of job titles to search for
            locations: List of locations to search for
            include_job_boards: Whether to include LinkedIn and Naukri URLs
        
        Returns:
            List of candidate URLs
        """
        urls = []
        
        # Load seed list if not already loaded
        if not self.seed_urls:
            self._load_seed_list()
        
        # Add seed list URLs
        urls.extend(self.seed_urls)
        print(f"   ✓ Using {len(self.seed_urls)} URLs from seed list")
        
        # Add LinkedIn and Naukri URLs if enabled
        filtering_config = self.config.get("filtering", {})
        if include_job_boards and (filtering_config.get("include_linkedin", True) or filtering_config.get("include_naukri", True)):
            print(f"   🔗 Generating LinkedIn and Naukri search URLs...")
            
            # LinkedIn URLs
            if filtering_config.get("include_linkedin", True):
                linkedin_urls = self.job_board_searcher.generate_linkedin_urls(
                    job_titles=job_titles,
                    locations=locations,
                    date_posted="Past week",
                    experience_level=None,
                    job_type=None,
                    remote="Remote" in locations
                )
                urls.extend(linkedin_urls)
                print(f"      ✓ Generated {len(linkedin_urls)} LinkedIn search URLs")
            
            # Naukri URLs
            if filtering_config.get("include_naukri", True):
                naukri_urls = self.job_board_searcher.generate_naukri_urls(
                    job_titles=job_titles,
                    locations=locations,
                    experience="0-5",
                    salary=""
                )
                urls.extend(naukri_urls)
                print(f"      ✓ Generated {len(naukri_urls)} Naukri search URLs")
        
        return urls

    async def generate_adaptive_queries(self, found_jobs: List[Dict[str, Any]]) -> Dict[str, List[str]]:
        """
        Analyze found jobs to generate new search terms and companies.
        Fulfills the 'Analysis' component of discovery.
        """
        if not found_jobs:
            return {"titles": [], "locations": [], "companies": []}
            
        print(f"   🤖 [Search Agent] Analyzing {len(found_jobs)} jobs for new discovery leads...")
        
        # Sample job info
        sample = "\n".join([f"- {j.get('title')} at {j.get('company')} ({j.get('location')})" for j in found_jobs[:10]])
        
        prompt = f"""Based on these jobs found:
{sample}

Analyze the job market trends. Suggest:
1. 3 alternative job titles used by these companies.
2. 2 nearby satellite locations (e.g. Noida if Delhi, Electronic City if Bangalore).
3. 5 similar companies that might have similar roles.

Return ONLY JSON:
{{"titles": ["...", "..."], "locations": ["...", "..."], "companies": ["...", "..." ]}}"""

        try:
            # Use invoke_json for reliability
            suggestions = self.ollama_client.invoke_json(prompt, model=self.config.get("model", "llama3.2"))
            if suggestions:
                print(f"      ✓ Analysis complete. Found {len(suggestions.get('companies', []))} new company leads.")
                return suggestions
        except Exception as e:
            print(f"      ✗ Adaptive analysis failed: {e}")
            
        return {"titles": [], "locations": [], "companies": []}
