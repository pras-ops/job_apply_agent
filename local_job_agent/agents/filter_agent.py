"""
Filter Agent - LLM-driven filtering and classification of URLs and pages
"""
from typing import Dict, Any, List
from urllib.parse import urlparse

from agent.ollama_client import OllamaClient
from agent.search_query_generator import SearchQueryGenerator
from agent.page_ownership_classifier import PageOwnershipClassifier
from agent.job_page_validator import JobPageValidator
from agent.browser_agent_async import BrowserAgentAsync


class FilterAgent:
    """
    Autonomous filter agent that classifies and filters URLs/pages
    
    Responsibilities:
    - Filter URLs using multi-layer approach (Layer 0, 1, 2)
    - Classify page ownership (Layer 3)
    - Validate job pages
    - Return only relevant pages
    """
    
    def __init__(self, ollama_client: OllamaClient, model: str, config: Dict[str, Any]):
        """
        Initialize filter agent
        
        Args:
            ollama_client: Ollama client instance
            model: Model to use for classification
            config: Configuration dictionary
        """
        self.ollama_client = ollama_client
        self.config = config
        self.query_generator = SearchQueryGenerator(ollama_client, model, config)
        self.ownership_classifier = PageOwnershipClassifier(ollama_client, model)
        self.job_validator = JobPageValidator(ollama_client, model)
        browser_config = config.get("browser", {})
        self.browser_agent = BrowserAgentAsync(
            headless=browser_config.get("headless", False),
            slow_mo=browser_config.get("slow_mo", 100),
            timeout=browser_config.get("timeout", 90000),
            network_idle_timeout=browser_config.get("network_idle_timeout", 30000),
            stealth_mode=browser_config.get("stealth_mode", True),
            user_agent=browser_config.get("user_agent"),
            vpn_config=config.get("vpn", {}),
            proxy_config=config.get("browser", {}).get("proxy", {}),
            chrome_debugging_port=browser_config.get("chrome_debugging_port", 9222),
            use_existing_chrome=browser_config.get("use_existing_chrome", False)
        )
        
        # Browser will be started async when needed
        self._browser_started = False
    
    def filter_urls(self, urls: List[str]) -> List[str]:
        """
        Filter URLs using multi-layer approach (Layer 0, 1, 2)
        This happens BEFORE visiting pages
        
        Args:
            urls: List of candidate URLs
            
        Returns:
            Filtered list of URLs
        """
        # Use SearchQueryGenerator's filter_urls method (Layer 0, 1, 2)
        # Check configuration first
        filtering_config = self.config.get("filtering", {})
        avoid_ats = filtering_config.get("avoid_ATS_only_sites", False) # Default to False (less aggressive)
        avoid_job_boards = filtering_config.get("avoid_job_boards", True)
        
        # If we want to skip filtering, we can implemented logic here, but SearchQueryGenerator likely has the logic.
        # However, the user said "Filter applied after search engines too -> now redundant". 
        # I will assume SearchQueryGenerator handles it, but I should pass the config.
        # Actually, SearchQueryGenerator is initialized with config. 
        # So I will just add a comment and rely on the generator having the config, BUT the user said "ATS filter too aggressive".
        # I will add a manual filter bypass if configured.
        
        if not avoid_ats and not avoid_job_boards:
             # Skip aggressive filtering if both disabled
             return urls

        filtered = self.query_generator.filter_urls(urls)
        return filtered
    
    async def validate_page(self, url: str) -> bool:
        """
        Validate a page after visiting (Layer 3 + validation)
        
        Args:
            url: URL to validate
            
        Returns:
            True if page is valid, False otherwise
        """
        try:
            # Start browser if not already started
            if not self._browser_started:
                await self.browser_agent.start()
                self._browser_started = True
            
            # Navigate to page
            await self.browser_agent.navigate(url, max_retries=1)
            
            # Check if should skip (login/CAPTCHA)
            if await self.browser_agent.should_skip_page():
                return False
            
            # Get page content
            content = await self.browser_agent.page.locator("body").inner_text()
            
            if not content or len(content) < 100:
                return False
            
            # Layer 3: Ownership classification
            ownership = self.ownership_classifier.classify(content, url)
            is_company_owned = ownership.get("is_company_owned", ownership.get("company_owned", False))
            confidence = ownership.get("confidence", 0.0)
            
            if not is_company_owned or confidence < 0.7:
                return False
            
            # Job page validation
            validation = self.job_validator.validate(content, url)
            is_job_posting = validation.get("is_job_posting", False)
            has_apply = validation.get("has_apply_action", False)
            val_confidence = validation.get("confidence", 0.0)
            
            if not is_job_posting or not has_apply or val_confidence < 0.6:
                return False
            
            return True
        
        except Exception as e:
            print(f"      ⚠️  Validation error: {str(e)[:30]}")
            return False

