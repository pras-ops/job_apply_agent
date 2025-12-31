"""
Search Agent - Generates search queries and discovers career pages
"""
import random
from typing import List, Dict, Any
from agent.ollama_client import OllamaClient


class SearchAgent:
    """
    Agent responsible for generating search queries and discovering career pages
    """
    
    def __init__(self, ollama_client: OllamaClient, job_titles: List[str], locations: List[str], model: str = "llama3.2:3b"):
        """
        Initialize search agent
        
        Args:
            ollama_client: Ollama client instance
            job_titles: List of job titles to search for
            locations: List of locations to search for
            model: Model to use for query generation
        """
        self.ollama_client = ollama_client
        self.job_titles = job_titles
        self.locations = locations
        self.model = model
    
    def generate_search_queries(self, num_queries: int = 5) -> List[str]:
        """
        Generate search queries using LLM
        
        Args:
            num_queries: Number of queries to generate
            
        Returns:
            List of search query strings
        """
        system_prompt = """You are a search query generator for finding job opportunities.
Generate diverse, effective search queries that would help discover company career pages.
Focus on queries that would find direct company career pages, not job boards.
Avoid queries that would return results from LinkedIn, Indeed, Glassdoor, etc."""
        
        prompt = f"""Generate {num_queries} simple, effective search queries to find company career pages for:
Job Titles: {', '.join(self.job_titles)}
Locations: {', '.join(self.locations)}

Make queries simple and direct. Examples:
- "software engineer careers remote"
- "frontend developer jobs india"
- "company careers page"

Return only the queries, one per line, no numbering or bullets. Keep queries short and simple."""
        
        response = self.ollama_client.invoke(prompt, model=self.model, system_prompt=system_prompt)
        
        # Parse queries from response - remove quotes and clean up
        queries = []
        for line in response.strip().split('\n'):
            q = line.strip()
            # Remove quotes if present
            q = q.strip('"').strip("'").strip()
            # Remove numbering/bullets
            q = q.lstrip('1234567890.-) ').strip()
            if q and len(q) > 5:  # Only add meaningful queries
                queries.append(q)
        
        # If LLM didn't generate enough, create some fallback queries
        while len(queries) < num_queries:
            title = random.choice(self.job_titles)
            location = random.choice(self.locations)
            queries.append(f"{title} {location} careers")
            queries.append(f"{title} {location} jobs")
            queries.append(f"{title} {location} apply")
        
        return queries[:num_queries]
    
    def filter_job_board_urls(self, urls: List[str], avoid_domains: List[str]) -> List[str]:
        """
        Filter out known job board URLs
        
        Args:
            urls: List of URLs to filter
            avoid_domains: List of domains to avoid
            
        Returns:
            Filtered list of URLs
        """
        filtered = []
        for url in urls:
            url_lower = url.lower()
            is_job_board = any(domain in url_lower for domain in avoid_domains)
            if not is_job_board:
                filtered.append(url)
        return filtered

