"""
Discovery Agent - Finds jobs using Google Dorks (Advanced Search Operators)
"""
import asyncio
import urllib.parse
from typing import List, Dict, Any

from agent.ollama_client import OllamaClient
from agent.browser_agent_async import BrowserAgentAsync

class DiscoveryAgent:
    """
    Agent that uses search engines and 'Google Dorks' to find ATS pages directly.
    Bypasses job boards and aggregators.
    """
    
    # Extensive ATS domains for dorking
    ATS_DOMAINS = [
        "greenhouse.io", "lever.co", "workday.com", "ashbyhq.com", 
        "breezy.hr", "smartrecruiters.com", "workable.com", 
        "recruitee.com", "teamtailor.com", "bamboohr.com",
        "jobvite.com", "icims.com", "taleo.net", "brassring.com",
        "oraclecloud.com", "successfactors.com", "adp.com",
        "ultipro.com", "rippling.com", "wellfound.com", 
        "otta.com", "startup.jobs", "remoteok.com"
    ]
    
    def __init__(self, ollama_client: OllamaClient, config: Dict[str, Any]):
        self.ollama_client = ollama_client
        self.config = config
        self.job_titles = config.get("job_titles", ["Software Engineer"])
        self.locations = config.get("locations", ["Remote"])
        
    async def discover_jobs(self, browser_agent: BrowserAgentAsync, limit: int = 50) -> List[str]:
        """
        Run Google Dorks to find job pages across dozens of platforms.
        """
        print(f"   🕵️  [Discovery] Starting Omni-Discovery (Deep Dorking)...")
        all_urls = []
        
        # 1. Build Diverse Query Sets
        query_sets = self._build_dork_queries()
        print(f"   🔍 [Discovery] Generated {len(query_sets)} query sets for {len(self.ATS_DOMAINS)} platforms")
        
        # 2. Run Searches (Limited to top 5 query sets to avoid aggressive blocking)
        for i, query in enumerate(query_sets[:5]):
            print(f"   🌐 [Discovery] Running query {i+1}/{min(5, len(query_sets))}: {query[:80]}...")
            try:
                urls = await self._search_google(browser_agent, query)
                if urls:
                    print(f"      ✓ Found {len(urls)} URLs from query")
                    all_urls.extend(urls)
                
                # Randomized delay to mimic human behavior
                import random
                await asyncio.sleep(random.uniform(5, 10))
            except Exception as e:
                print(f"      ✗ Query failed: {e}")
        
        # 3. Add Contextual Discovery (Non-ATS specific career pages)
        print(f"   🎯 [Discovery] Running Contextual Location-based discovery...")
        context_queries = self._build_context_queries()
        for query in context_queries[:2]:
            try:
                urls = await self._search_google(browser_agent, query)
                all_urls.extend(urls)
            except:
                pass
        
        # 4. Deduplicate and return
        unique_urls = list(set(all_urls))
        print(f"   ✅ [Discovery] Total unique URLs discovered: {len(unique_urls)}")
        return unique_urls[:limit]

    def _build_dork_queries(self) -> List[str]:
        """
        Construct grouped dorks for maximum efficiency.
        """
        queries = []
        titles_str = " OR ".join([f'"{t}"' for t in self.job_titles[:5]])
        titles_group = f"({titles_str})"
        
        loc_str = " ".join([f'"{l}"' for l in self.locations[:3] if l.lower() != "remote"])
        if "Remote" in [l.lower() for l in self.locations]:
            loc_str += " Remote"
            
        # Group domains to avoid 2048 char limit in Google
        # Cluster 1: High-tier tech (Greenhouse, Lever, Ashby)
        queries.append(f'site:greenhouse.io OR site:lever.co OR site:ashbyhq.com {titles_group} {loc_str}')
        
        # Cluster 2: Enterprise (Workday, Oracle, SuccessFactors)
        queries.append(f'site:myworkdayjobs.com OR site:oraclecloud.com OR site:successfactors.com {titles_group} {loc_str}')
        
        # Cluster 3: Modern/Startup (Workable, Breezy, Recruitee)
        queries.append(f'site:workable.com OR site:breezy.hr OR site:recruitee.com {titles_group} {loc_str}')
        
        # Cluster 4: European/Global (Teamtailor, SmartRecruiters, Jobvite)
        queries.append(f'site:teamtailor.com OR site:smartrecruiters.com OR site:jobvite.com {titles_group} {loc_str}')

        # Cluster 5: Direct Career Platforms (Startup.jobs, Wellfound, Otta)
        queries.append(f'site:wellfound.com/jobs OR site:startup.jobs/careers OR site:otta.com {titles_group}')
        
        return queries

    def _build_context_queries(self) -> List[str]:
        """
        Dorks to find career pages by location/intent rather than specific ATS.
        """
        queries = []
        main_title = self.job_titles[0]
        main_loc = self.locations[0]
        
        # Dork for "Careers" pages in specific regions
        queries.append(f'intitle:"careers" "{main_title}" "{main_loc}"')
        
        # Dork for "Apply now" on specific portals
        queries.append(f'inurl:"job-detail" "{main_title}" {main_loc}')
        
        return queries

    async def _search_google(self, browser_agent: BrowserAgentAsync, query: str) -> List[str]:
        """
        Execute search on Google and extract results.
        Uses heuristics to find search result links.
        """
        encoded_query = urllib.parse.quote(query)
        search_url = f"https://www.google.com/search?q={encoded_query}&num=20&hl=en"
        
        await browser_agent.navigate(search_url)
        await asyncio.sleep(2) # Wait for results
        
        # Check for captcha
        if "captcha" in browser_agent.page.url.lower():
            print("      ⚠️  Google CAPTCHA detected! Skipping...")
            return []
            
        # Extract links using simple JS
        # Google results are typically in <a> tags within specific containers
        # We'll grab all links and filter for our known ATS domains
        
        links = await browser_agent.page.evaluate("""
            () => {
                const anchors = Array.from(document.querySelectorAll('a'));
                return anchors.map(a => a.href);
            }
        """)
        
        valid_urls = []
        for link in links:
            # Filter for ATS domains
            if any(ats in link for ats in self.ATS_DOMAINS):
                # Filter out google cache/translate links
                if "google.com" not in link and "webcache" not in link:
                    valid_urls.append(link)
                    
        return valid_urls
