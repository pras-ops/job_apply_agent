"""
LLM Navigator - Uses LLM to intelligently navigate through pages to find job listings
"""
import json
import re
import time
import asyncio
from typing import Dict, Any, List, Optional
from agent.ollama_client import OllamaClient


class LLMNavigator:
    """
    Uses LLM to analyze pages and decide navigation actions (click links, fill forms, search)
    """
    
    def __init__(self, ollama_client: OllamaClient, model: str = "llama3.2:3b", decision_tracker=None):
        """
        Initialize LLM navigator
        
        Args:
            ollama_client: Ollama client instance
            model: Model to use
            decision_tracker: Decision tracker for logging
        """
        self.ollama_client = ollama_client
        self.model = model
        self.decision_tracker = decision_tracker
        self.navigation_path = []  # Track navigation path
    
    async def analyze_page_and_decide_action(self, page_info: Dict[str, Any], 
                                       job_titles: List[str], locations: List[str]) -> Dict[str, Any]:
        """
        Use LLM to analyze page and decide what action to take next.
        Optimized for Deepseek-R1:1.5b with short, crisp output.
        """
        system_prompt = """You are a precision web navigator. Analyze the page state and decide the NEXT action.
        Output MUST be EXCLUSIVELY a JSON object. No preamble, no postamble, no markdown. Be crisp.

        Actions:
        - "click_link": { "action": "click_link", "target": "URL", "reasoning": "short" }
        - "fill_search": { "action": "fill_search", "target": "query", "reasoning": "short" }
        - "extract_jobs": { "action": "extract_jobs", "reasoning": "listings visible" }
        - "skip": { "action": "skip", "reasoning": "useless" }"""
        
        # Build Semantic View
        links_context = ""
        if page_info.get("links"):
            links_context = "Top Links:\n" + "\n".join([
                f"- [{l.get('text', 'Link')}] -> {l.get('url')}" 
                for l in page_info["links"][:15]
            ])

        forms_context = ""
        if page_info.get("forms"):
            forms_context = "Form Fields:\n" + "\n".join([
                f"- {f.get('tag')} [{f.get('type')}]: name='{f.get('name')}', placeholder='{f.get('placeholder')}'"
                for f in page_info["forms"][:8]
            ])

        prompt = f"""URL: {page_info.get('url')}
        Goal: Find {', '.join(job_titles[:2])} in {', '.join(locations[:2])}

        --- PAGE STATE ---
        {links_context}
        {forms_context}
        Content: {page_info.get('content', '')[:1000]}
        ------------------

        Action? ONLY JSON."""

        try:
            # Deepseek Optimized: use invoke_json
            parsed = self.ollama_client.invoke_json(prompt, model=self.model, system_prompt=system_prompt)
            
            if parsed:
                if self.decision_tracker:
                    self.decision_tracker.log_decision(
                        decision_type="navigation_action",
                        input_data={"url": page_info.get('url')},
                        llm_output=parsed,
                        final_decision=parsed.get("action")
                    )
                return parsed
        except Exception as e:
            print(f"      ✗ Nav Decision Error: {e}")
            
        return {"action": "skip", "reasoning": "nav logic failed"}
    
    async def _extract_links_info(self, page) -> str:
        """Extract information about links on the page"""
        try:
            links = []
            link_elements = await page.locator("a[href]").all()
            link_elements = link_elements[:30]  # First 30 links
            
            for link in link_elements:
                try:
                    href = await link.get_attribute("href")
                    count = await link.count()
                    text = (await link.inner_text())[:100] if count > 0 else ""
                    if href:
                        links.append(f"- {text.strip()}: {href}")
                except:
                    continue
            
            return "\n".join(links) if links else "No links found"
        except:
            return "Error extracting links"
    
    async def _extract_forms_info(self, page) -> str:
        """Extract information about forms on the page"""
        try:
            forms = []
            form_elements = await page.locator("form, input[type='search'], input[type='text']").all()
            form_elements = form_elements[:10]
            
            for form in form_elements:
                try:
                    form_type = await form.get_attribute("type") or "form"
                    placeholder = await form.get_attribute("placeholder") or ""
                    name = await form.get_attribute("name") or ""
                    forms.append(f"- {form_type}: {name} {placeholder}")
                except:
                    continue
            
            return "\n".join(forms) if forms else "No forms found"
        except:
            return "Error extracting forms"
    
    async def execute_action(self, action: Dict[str, Any], page, base_url: str, 
                      job_titles: List[str], locations: List[str]) -> Dict[str, Any]:
        """
        Execute the action decided by LLM
        
        Returns:
            {
                "success": bool,
                "new_url": str or None,
                "content": str or None,
                "message": str
            }
        """
        action_type = action.get("action", "skip")
        target = action.get("target", "")
        
        self.navigation_path.append({
            "action": action_type,
            "target": target,
            "url": base_url,
            "timestamp": time.time()
        })
        
        if action_type == "click_link":
            return self._click_link(page, target, base_url)
        elif action_type == "fill_search":
            return self._fill_search_form(page, target, job_titles, locations)
        elif action_type == "extract_jobs":
            content = await page.locator("body").inner_text() if page else ""
            return {
                "success": True,
                "new_url": base_url,
                "content": content,
                "message": "Page contains job listings"
            }
        else:  # skip
            return {
                "success": False,
                "new_url": None,
                "content": None,
                "message": "Skipping page"
            }
    
    async def _click_link(self, page, link_url: str, base_url: str) -> Dict[str, Any]:
        """Click a link on the page"""
        from urllib.parse import urljoin
        
        try:
            # Try to find and click the link
            full_url = urljoin(base_url, link_url) if not link_url.startswith("http") else link_url
            
            # Try multiple strategies to find the link
            link_found = False
            
            # Strategy 1: Find by href
            try:
                link = page.locator(f'a[href*="{link_url}"]').first
                if link.count() > 0:
                    link.scroll_into_view_if_needed()
                    time.sleep(0.5)
                    link.click(timeout=5000)
                    link_found = True
            except:
                pass
            
            # Strategy 2: Navigate directly if link not found
            if not link_found:
                try:
                    page.goto(full_url, timeout=60000, wait_until="domcontentloaded")
                    link_found = True
                except:
                    pass
            
            if link_found:
                # Wait for page to load
                try:
                    page.wait_for_load_state("domcontentloaded", timeout=20000)
                    time.sleep(2)
                    content = page.locator("body").inner_text()
                    return {
                        "success": True,
                        "new_url": full_url,
                        "content": content,
                        "message": f"Navigated to {full_url}"
                    }
                except:
                    content = await page.locator("body").inner_text() if page else ""
                    return {
                        "success": True,
                        "new_url": full_url,
                        "content": content,
                        "message": f"Navigated to {full_url} (content may be incomplete)"
                    }
            else:
                return {
                    "success": False,
                    "new_url": None,
                    "content": None,
                    "message": f"Could not find or click link: {link_url}"
                }
        except Exception as e:
            return {
                "success": False,
                "new_url": None,
                "content": None,
                "message": f"Error clicking link: {str(e)}"
            }
    
    async def _fill_search_form(self, page, search_query: str, job_titles: List[str], locations: List[str]) -> Dict[str, Any]:
        """Fill search form and submit"""
        try:
            # Find search input
            search_input = None
            
            # Try multiple selectors
            selectors = [
                'input[type="search"]',
                'input[name*="search"]',
                'input[placeholder*="search" i]',
                'input[placeholder*="job" i]',
                'input[placeholder*="title" i]',
                'input[id*="search"]',
                'input[class*="search"]'
            ]
            
            for selector in selectors:
                try:
                    input_elem = page.locator(selector).first
                    if input_elem.count() > 0 and input_elem.is_visible(timeout=2000):
                        search_input = input_elem
                        break
                except:
                    continue
            
            if not search_input:
                return {
                    "success": False,
                    "new_url": None,
                    "content": None,
                    "message": "No search input found"
                }
            
            # Build search query
            if not search_query:
                # Use job titles and locations
                query_parts = []
                if job_titles:
                    query_parts.append(job_titles[0])
                if locations:
                    query_parts.append(locations[0])
                search_query = " ".join(query_parts)
            
            # Fill search input
            await search_input.scroll_into_view_if_needed()
            await asyncio.sleep(0.5)
            await search_input.fill(search_query)
            await asyncio.sleep(1)
            
            # Find and click search button
            search_button = None
            button_selectors = [
                'button[type="submit"]',
                'button:has-text("Search")',
                'button:has-text("Find")',
                'input[type="submit"]',
                'button[class*="search"]'
            ]
            
            for selector in button_selectors:
                try:
                    button = page.locator(selector).first
                    if await button.count() > 0 and await button.is_visible(timeout=2000):
                        search_button = button
                        break
                except:
                    continue
            
            if search_button:
                await search_button.scroll_into_view_if_needed()
                await asyncio.sleep(0.5)
                await search_button.click(timeout=5000)
            else:
                # Try pressing Enter
                await search_input.press("Enter")
            
            # Wait for results
            await asyncio.sleep(3)
            try:
                await page.wait_for_load_state("domcontentloaded", timeout=20000)
            except:
                pass
            
            content = await page.locator("body").inner_text()
            current_url = page.url
            
            return {
                "success": True,
                "new_url": current_url,
                "content": content,
                "message": f"Search executed: {search_query}"
            }
            
        except Exception as e:
            return {
                "success": False,
                "new_url": None,
                "content": None,
                "message": f"Error filling search form: {str(e)}"
            }
    
    def get_navigation_path(self) -> List[Dict[str, Any]]:
        """Get the navigation path taken"""
        return self.navigation_path
    
    def reset_path(self):
        """Reset navigation path"""
        self.navigation_path = []

