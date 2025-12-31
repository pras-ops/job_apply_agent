"""
Structured Extractor - Selector/Regex based job extraction for major platforms
"""
import re
import logging
from typing import List, Dict, Any
from urllib.parse import urljoin

logger = logging.getLogger(__name__)

class StructuredExtractor:
    """
    Extracts jobs using robust selectors and regex instead of LLMs.
    Target platforms: LinkedIn, Naukri, Indeed
    """
    
    def __init__(self):
        pass
        
    async def extract_jobs(self, page, url: str) -> List[Dict[str, Any]]:
        """
        Extract jobs from page using site-specific selectors
        
        Args:
            page: Playwright page object
            url: Current page URL
            
        Returns:
            List of job dictionaries or [] if no match/no jobs
        """
        jobs = []
        domain = url.lower()
        
        try:
            if "linkedin.com" in domain:
                jobs = await self._extract_linkedin(page)
            elif "naukri.com" in domain:
                jobs = await self._extract_naukri(page)
            
            # Post-processing
            for job in jobs:
                if not job.get("url") or job["url"].startswith("/"):
                    job["url"] = urljoin(url, job.get("url", ""))
                    
            if jobs:
                logger.info(f"Structured extractor found {len(jobs)} jobs on {domain}")
                
        except Exception as e:
            logger.error(f"Structured extraction error for {url}: {e}")
            
        return jobs
    
    async def _extract_linkedin(self, page) -> List[Dict[str, Any]]:
        """Extract jobs from LinkedIn search results"""
        jobs = []
        
        # Selectors for LinkedIn Job Cards
        # Try multiple common patterns
        card_selectors = [
            "li.jobs-search-results__list-item",
            "div.job-card-container",
            "li.occludable-update"
        ]
        
        for selector in card_selectors:
            cards = await page.locator(selector).all()
            if len(cards) > 0:
                print(f"      ✓ Identifying LinkedIn jobs using selector: {selector}")
                for card in cards:
                    try:
                        title_el = card.locator(".job-card-list__title, .artdeco-entity-lockup__title")
                        company_el = card.locator(".job-card-container__company-name, .artdeco-entity-lockup__subtitle")
                        location_el = card.locator(".job-card-container__metadata-item, .artdeco-entity-lockup__caption")
                        link_el = card.locator("a.job-card-list__title, a.artdeco-entity-lockup__title")
                        
                        if await title_el.count() > 0:
                            title = await title_el.first.inner_text()
                            company = await company_el.first.inner_text() if await company_el.count() > 0 else ""
                            location = await location_el.first.inner_text() if await location_el.count() > 0 else ""
                            url_suffix = await link_el.first.get_attribute("href") if await link_el.count() > 0 else ""
                            
                            jobs.append({
                                "title": title.strip(),
                                "company": company.strip(),
                                "location": location.strip(),
                                "url": url_suffix,
                                "source": "linkedin"
                            })
                    except:
                        continue
                break # Stop if we found jobs with one selector
                
        return jobs

    async def _extract_naukri(self, page) -> List[Dict[str, Any]]:
        """Extract jobs from Naukri search results"""
        jobs = []
        
        # Naukri usually uses 'srp-jobtuple-wrapper' class or similar
        cards = await page.locator("div.srp-jobtuple-wrapper").all()
        
        if len(cards) == 0:
             # Try fallback selector
             cards = await page.locator("article.jobTuple").all()
             
        if len(cards) > 0:
            print(f"      ✓ Identifying Naukri jobs ({len(cards)} cards)")
            for card in cards:
                try:
                    title_el = card.locator("a.title")
                    company_el = card.locator("a.comp-name")
                    location_el = card.locator("span.loc-wrap")
                    
                    if await title_el.count() > 0:
                        title = await title_el.first.inner_text()
                        company = await company_el.first.inner_text() if await company_el.count() > 0 else ""
                        location = await location_el.first.inner_text() if await location_el.count() > 0 else ""
                        url = await title_el.first.get_attribute("href")
                        
                        jobs.append({
                            "title": title.strip(),
                            "company": company.strip(),
                            "location": location.strip(),
                            "url": url,
                            "source": "naukri"
                        })
                except:
                    continue
                    
        return jobs
