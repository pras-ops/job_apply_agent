"""
Search Query Generator - Generates company-style job search queries with operators
"""
import json
import re
import logging
from typing import List
from urllib.parse import urlparse
from agent.ollama_client import OllamaClient

logger = logging.getLogger(__name__)


class SearchQueryGenerator:
    """
    Generates search queries using search operators to find company-owned job pages
    """
    
    def __init__(self, ollama_client: OllamaClient, model: str, config: dict = None):
        """
        Initialize search query generator
        
        Args:
            ollama_client: Ollama client instance
            model: Model to use for query generation
            config: Configuration dictionary (optional)
        """
        self.ollama_client = ollama_client
        self.model = model
        self.config = config or {}
        # Get filtering preferences from config
        self.avoid_ATS = self.config.get("filtering", {}).get("avoid_ATS_only_sites", True)
        self.avoid_job_boards = self.config.get("filtering", {}).get("avoid_job_boards", True)
        self.avoid_enterprise = self.config.get("filtering", {}).get("avoid_enterprise_sites", True)
    
    # FORBIDDEN: LLM must NEVER generate queries with these domains
    FORBIDDEN_DOMAINS = [
        "amazon.com", "google.com", "facebook.com", "microsoft.com",
        "apple.com", "uber.com", "netflix.com", "meta.com",
        "infosys.com", "tcs.com", "wipro.com", "accenture.com",
        "oracle.com", "ibm.com", "salesforce.com", "adobe.com",
        "twitter.com", "x.com"
    ]
    
    # Fallback templates (safe deterministic queries)
    FALLBACK_QUERIES = [
        'site:.com inurl:careers "Frontend Developer" "Join our team" -site:linkedin.com -site:indeed.com',
        'site:.io inurl:jobs "Software Engineer" "Apply now" -site:glassdoor.com',
        'site:.com inurl:careers "React Developer" "Remote" -site:monster.com',
        'site:.in inurl:careers "Frontend" "Hiring" -site:naukri.com',
        'inurl:careers "Frontend Engineer" "apply here" -site:linkedin.com',
        'site:.com inurl:jobs "Software Engineer" "We are hiring" -site:glassdoor.com',
        'site:.io inurl:careers "Developer" "Work with us" -site:indeed.com',
        'inurl:join-us "Frontend Developer" "Remote" -site:linkedin.com',
        'site:.com inurl:careers "Engineer" "Join our team" -site:glassdoor.com',
        'site:.in inurl:jobs "Developer" "Apply now" -site:naukri.com'
    ]
    
    # Hard domain blocklist (Layer 1) - Strong job board exclusion
    BLOCKED_DOMAINS = [
        "linkedin.com", "indeed.com", "glassdoor.com", "monster.com",
        "shine.com", "naukri.com", "simplyhired.com", "jobted.com",
        "ziprecruiter.com", "arc.dev", "weworkremotely.com",
        "careerbuilder.com", "dice.com", "stackoverflow.com/jobs",
        "builtin.com", "crossover.com", "wellfound.com",
        "angellist.com", "remote.co", "flexjobs.com"
    ]
    
    # ATS blocklist (Layer 2)
    BLOCKED_ATS = [
        "workday.com", "successfactors.com", "oraclecloud.com",
        "icims.com", "greenhouse.io", "lever.co",
        "bamboohr.com", "smartrecruiters.com"
    ]
    
    # Aggregator URL patterns (Layer 0 - applied before visiting)
    AGGREGATOR_PATTERNS = [
        "/jobs?", "/jobs/", "/job/", "/job-description",
        "/search", "/browse", "/listing", "/posting"
    ]

    def generate_queries(self, job_title: str, location: str, num_queries: int = 5) -> List[str]:
        """
        Generate diverse search queries with robust parsing and sanitization
        """
        try:
            # 1. Try LLM Generation
            prompt = f"""Generate {num_queries} advanced Google search queries to find {job_title} jobs in {location}.
            Use operators like site:, inurl:, -site: to exclude job boards.
            Target company career pages directly.
            
            Example output format (JSON):
            ["site:.com inurl:careers '{job_title}'", "site:.io inurl:jobs '{job_title}'"]"""
            
            response = self.ollama_client.invoke(prompt, model=self.model)
            
            # Robust parsing (JSON -> Regex -> Split)
            queries = []
            try:
                queries = json.loads(response)
            except:
                # Try finding JSON array in text
                match = re.search(r'\[.*\]', response, re.DOTALL)
                if match:
                    try:
                        queries = json.loads(match.group(0))
                    except:
                        pass
                
                if not queries:
                    # Fallback to line splitting
                    queries = [q.strip().strip('"').strip("'") for q in response.split('\n') if 'site:' in q]

            # 2. Sanitize and Validate
            valid_queries = []
            for q in queries:
                q_lower = q.lower()
                # Check forbidden domains
                if any(bad in q_lower for bad in self.FORBIDDEN_DOMAINS):
                    continue
                # Enforce exclusions
                if " -site:" not in q:
                    q += " -site:linkedin.com -site:indeed.com"
                valid_queries.append(q)
                
            if valid_queries:
                return valid_queries[:num_queries]
                
        except Exception as e:
            logger.warning(f"Query generation failed: {e}")
            
        # 3. Fallback to determininstic templates
        logger.info("Using fallback query templates")
        fallbacks = []
        for template in self.FALLBACK_QUERIES:
            # Simple replacement
            q = template.replace("Frontend Developer", job_title).replace("Software Engineer", job_title)
            # Add location if not present
            if location.lower() not in q.lower() and "remote" not in q.lower():
                q = q.replace(f'"{job_title}"', f'"{job_title}" "{location}"')
            fallbacks.append(q)
            
        return fallbacks[:num_queries]
    
    def _sanitize_query(self, q: str) -> str:
        """Sanitize a single query string"""
        q = q.strip()
        q = re.sub(r'\s+', ' ', q)
        return q

    def _query_contains_forbidden(self, query: str) -> bool:
        """Check if query contains forbidden phrases"""
        q_lower = query.lower()
        if any(d in q_lower for d in self.FORBIDDEN_DOMAINS):
            return True
        return False
        
    def filter_urls(self, urls: List[str]) -> List[str]:
        """Filter URLs based on blocklists"""
        filtered = []
        for url in urls:
            try:
                parsed = urlparse(url)
                domain = parsed.netloc.lower()
                path = parsed.path.lower()
                
                # Check forbidden domains
                if any(bad in domain for bad in self.FORBIDDEN_DOMAINS):
                    continue
                    
                # Check aggregator patterns
                if any(pat in path for pat in self.AGGREGATOR_PATTERNS):
                    # Only skip if it's strictly a job board pattern, 
                    # but be careful not to skip company job pages
                    if any(board in domain for board in self.BLOCKED_DOMAINS):
                         continue

                # Check blocklists
                if self.avoid_job_boards and any(blocked in domain for blocked in self.BLOCKED_DOMAINS):
                    # Exception for whitelisted major boards if specifically allowed
                    # but by default we block them
                    continue
                    
                if self.avoid_ATS and any(ats in domain for ats in self.BLOCKED_ATS):
                    continue
                    
                filtered.append(url)
            except:
                continue
        return filtered
