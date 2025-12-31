"""
Extract Agent - Intelligently navigates through pages to find and extract jobs
"""
import asyncio
import json
import re
import time
from typing import Dict, Any, List
from urllib.parse import urljoin
from agent.ollama_client import OllamaClient
from agent.job_extractor import JobExtractor
from agent.llm_navigator import LLMNavigator
from agent.browser_agent_async import BrowserAgentAsync


class ExtractAgent:
    """
    Autonomous extract agent that intelligently navigates to find jobs
    
    Responsibilities:
    - Navigate step-by-step through pages using LLM decisions
    - Find search forms and fill them
    - Extract job listings
    - Match jobs from lists
    """
    
    # Loop prevention constants
    MAX_NAV_STEPS = 10
    MAX_REPEATED_PAGE = 2
    
    def __init__(self, ollama_client: OllamaClient, model: str, navigation_model: str = None):
        """
        Initialize extract agent
        
        Args:
            ollama_client: Ollama client instance
            model: Model to use for extraction
            navigation_model: Model to use for navigation/link finding (defaults to model if not provided)
        """
        self.ollama_client = ollama_client
        self.job_extractor = JobExtractor(ollama_client, model)
        # Use navigation_model for link finding, fallback to deepseek if not provided
        self.navigation_model = navigation_model or "deepseek-r1:1.5b"
        self.llm_navigator = LLMNavigator(ollama_client, self.navigation_model)
        # Track visited URLs to prevent loops
        self.visited_urls = set()
        self.page_visit_count = {}  # Track how many times we've visited each page
    
    async def _check_job_elements_visible(self, page) -> bool:
        """
        Check if job-related elements are visible on page (heuristic check before LLM)
        Also runs PageValidator to catch login walls.
        
        Returns True if job cards/listings are detected on the page
        """
        # 0. Run PageValidator first
        from agents.page_validator import PageValidator
        validator = PageValidator()
        is_valid, reason = await validator.validate_page(page)
        if not is_valid:
            print(f"         🛑 Page Validator Blocked: {reason}")
            return False

        try:
            # Common job listing selectors (based on EasyApplyJobsBot patterns)
            job_selectors = [
                'li[data-occludable-job-id]',  # LinkedIn pattern
                '.job-card',
                '.job-listing',
                '.job-item',
                '[data-job-id]',
                'article[data-job-id]',
                '.position',
                '.opening',
                'div[class*="job"]',
                'div[class*="position"]',
                'div[class*="opening"]',
                'a[href*="/job/"]',
                'a[href*="/jobs/"]',
                'a[href*="/careers/"]',
                'a[href*="/position/"]',
            ]
            
            # Check if any job elements exist
            for selector in job_selectors:
                try:
                    elements = page.locator(selector)
                    count = await elements.count()
                    if count > 0:
                        # Verify at least one is visible
                        first_element = elements.first
                        if await first_element.is_visible(timeout=1000):
                            return True
                except:
                    continue
            
            # Also check URL patterns that indicate job listing pages
            current_url = page.url.lower()
            job_url_patterns = [
                '/jobs', '/job/', '/careers/', '/positions', '/openings',
                '/search', '/results', '/list', '/apply'
            ]
            if any(pattern in current_url for pattern in job_url_patterns):
                # Check if page has substantial content (likely job listings)
                content = await page.locator("body").inner_text()
                if len(content) > 2000:  # Substantial content suggests job listings
                    return True
            
            return False
        except Exception as e:
            # On error, assume no jobs visible (conservative)
            return False
        job_keywords = [
            "job", "career", "position", "opening", "vacancy", "hiring",
            "apply", "opportunity", "role", "engineer", "developer"
        ]
        
        try:
            # Check page content
            content = await page.content()
            content_lower = content.lower()
            
            # Count job-related keywords
            keyword_count = sum(1 for keyword in job_keywords if keyword in content_lower)
            
            # Check for visible job-related buttons/links
            for keyword in ["apply", "view jobs", "open positions", "see openings"]:
                try:
                    element = page.get_by_role("button", name=keyword, exact=False)
                    if await element.count() > 0:
                        return True
                except:
                    pass
                
                try:
                    element = page.get_by_role("link", name=keyword, exact=False)
                    if await element.count() > 0:
                        return True
                except:
                    pass
            
            # If enough keywords found, likely a job page
            return keyword_count >= 3
        except:
            return False
    
    async def _extract_and_filter_job_links(self, page_info: Dict[str, Any], current_url: str, session_visited: set) -> List[Dict[str, Any]]:
        """Batch extract and filter links before showing to LLM (heuristic first)"""
        if not page_info.get("links"):
            return []
        
        job_links = []
        job_keywords = ["job", "career", "position", "opening", "apply", "vacancy", "hiring", "opportunity"]
        
        for link in page_info["links"]:
            link_url = link.get("url", "")
            link_text = link.get("text", "").lower()
            
            # Skip hash-only links
            if self._is_hash_only_link(link_url, current_url):
                continue
            
            # Skip already visited
            link_normalized = self._normalize_url(link_url)
            if link_normalized in session_visited:
                continue
            
            # Heuristic: Check if link looks job-related
            is_job_link = False
            if any(keyword in link_text for keyword in job_keywords):
                is_job_link = True
            elif any(keyword in link_url.lower() for keyword in ["/job", "/career", "/position", "/opening", "/apply"]):
                is_job_link = True
            
            if is_job_link:
                job_links.append(link)
        
        # Sort by relevance (more keywords = higher priority)
        job_links.sort(key=lambda x: sum(1 for kw in job_keywords if kw in x.get("text", "").lower()), reverse=True)
        
        return job_links[:20]  # Return top 20 most relevant
    
    async def _check_content_changed(self, page, previous_content_hash: str = None) -> tuple[bool, str]:
        """Check if page content actually changed (not just URL)"""
        try:
            # Get main content area
            content = await page.evaluate("""
                () => {
                    const main = document.querySelector('main') || document.body;
                    return main.innerText || '';
                }
            """)
            
            # Create simple hash
            import hashlib
            content_hash = hashlib.md5(content.encode()).hexdigest()
            
            if previous_content_hash:
                changed = content_hash != previous_content_hash
                return changed, content_hash
            else:
                return True, content_hash  # First check, always consider changed
        except:
            return True, ""  # On error, assume changed
    
    async def _extract_page_info(self, browser_agent: BrowserAgentAsync, url: str) -> Dict[str, Any]:
        """Extract complete page content, links, and form information"""
        print(f"         🔄 Extracting page information...")
        start_time = time.time()
        try:
            page = browser_agent.page
            
            # Get full page content (not truncated)
            print(f"         ⏳ Getting page content...")
            content = await page.locator("body").inner_text()
            print(f"         ✓ Got page content ({len(content)} chars)")
            
            # Also get HTML structure for forms (more reliable)
            html_content = ""
            try:
                html_content = await page.content()
            except:
                pass
            
            # Extract all links with more context
            links = []
            try:
                print(f"         ⏳ Extracting links...")
                link_elements = await page.locator("a[href]").all()
                print(f"         ✓ Found {len(link_elements)} links, processing first 100...")
                for link in link_elements[:100]:  # More links for better context
                    try:
                        href = await link.get_attribute("href")
                        if not href:
                            continue
                        
                        # Get link text and surrounding context
                        text = ""
                        try:
                            text = (await link.inner_text())[:150] if await link.count() > 0 else ""
                        except:
                            pass
                        
                        # Get parent element context
                        parent_text = ""
                        try:
                            parent = link.locator("..")
                            if await parent.count() > 0:
                                parent_text = (await parent.inner_text())[:100]
                        except:
                            pass
                        
                        full_url = urljoin(url, href) if not href.startswith("http") else href
                        links.append({
                            "url": full_url,
                            "text": text.strip(),
                            "href": href,
                            "context": parent_text[:100] if parent_text else ""
                        })
                    except:
                        continue
            except:
                pass
            
            # Extract form inputs with complete details
            forms = []
            try:
                print(f"         ⏳ Extracting forms/inputs...")
                # Get all form-related elements
                inputs = await page.locator("input, select, textarea").all()
                print(f"         ✓ Found {len(inputs)} form elements, processing first 30...")
                for inp in inputs[:30]:  # More inputs
                    try:
                        tag_name = await inp.evaluate("el => el.tagName.toLowerCase()")
                        input_type = await inp.get_attribute("type") or "text"
                        placeholder = await inp.get_attribute("placeholder") or ""
                        name = await inp.get_attribute("name") or ""
                        id_attr = await inp.get_attribute("id") or ""
                        class_attr = await inp.get_attribute("class") or ""
                        
                        # Get label text if available
                        label_text = ""
                        try:
                            if id_attr:
                                label = page.locator(f'label[for="{id_attr}"]')
                                if await label.count() > 0:
                                    label_text = (await label.inner_text())[:100]
                        except:
                            pass
                        
                        # Get parent form context
                        form_context = ""
                        try:
                            form = inp.locator("xpath=ancestor::form[1]")
                            if await form.count() > 0:
                                form_context = (await form.inner_text())[:200]
                        except:
                            pass
                        
                        forms.append({
                            "tag": tag_name,
                            "type": input_type,
                            "placeholder": placeholder,
                            "name": name,
                            "id": id_attr,
                            "class": class_attr,
                            "label": label_text,
                            "form_context": form_context
                        })
                    except:
                        continue
            except:
                pass
            
            elapsed = time.time() - start_time
            print(f"         ✓ Page info extracted in {elapsed:.1f}s: {len(links)} links, {len(forms)} forms")
            return {
                "url": url,
                "content": content,  # Full content, not truncated
                "html": html_content[:5000] if html_content else "",  # HTML snippet for form analysis
                "links": links,
                "forms": forms,
                "success": True
            }
        except Exception as e:
            elapsed = time.time() - start_time
            print(f"         ✗ Page info extraction failed in {elapsed:.1f}s: {str(e)[:50]}")
            return {
                "url": url,
                "content": "",
                "html": "",
                "links": [],
                "forms": [],
                "success": False,
                "error": str(e)
            }
    
    async def _llm_decide_next_action(self, page_info: Dict[str, Any], job_titles: List[str], locations: List[str], session_visited: set = None) -> Dict[str, Any]:
        """Ask LLM what to do next to find jobs by delegating to LLMNavigator"""
        print(f"         🔄 Asking LLM (Deepseek) to decide navigation...")
        try:
            return await self.llm_navigator.analyze_page_and_decide_action(
                page_info=page_info,
                job_titles=job_titles,
                locations=locations
            )
        except Exception as e:
            print(f"         ✗ Nav decision error: {e}")
            return {"action": "skip", "reasoning": "delegation failed"}

    
    async def _find_and_fill_search_form(self, browser_agent: BrowserAgentAsync, job_title: str, location: str) -> bool:
        """Find search form and fill it with job title and location"""
        print(f"         🔍 Starting search form filling process...")
        start_time = time.time()
        try:
            page = browser_agent.page
            
            # Ask LLM to identify search form fields
            print(f"         ⏳ Extracting page info for form analysis...")
            page_info = await self._extract_page_info(browser_agent, page.url)
            print(f"         ✓ Page info extracted, asking LLM to identify form fields...")
            
            system_prompt = """You are a form analyzer. Identify form fields for job title and location.

CRITICAL: Return ONLY valid JSON, no other text.

Return ONLY this JSON format:
{"job_title_field": {"selector": "...", "name": "...", "id": "..."}, "location_field": {"selector": "...", "name": "...", "id": "..."}, "search_button": {"selector": "...", "text": "..."}, "reasoning": "brief"}"""
            
            forms_text = "\n".join([
                f"- {form['tag']}: name='{form['name']}', id='{form['id']}', placeholder='{form['placeholder']}'"
                for form in page_info["forms"][:10]
            ]) if page_info["forms"] else "No forms found"
            
            prompt = f"""Find form fields for job search.

Job: {job_title}
Location: {location}

Forms:
{forms_text[:800]}

Page content:
{page_info["content"][:1500]}

Return JSON with job_title_field, location_field, search_button selectors."""
            
            try:
                parsed = self.ollama_client.invoke_json(prompt, model=self.navigation_model, system_prompt=system_prompt)
                
                if parsed:
                    job_field = parsed.get("job_title_field", {})
                    location_field = parsed.get("location_field", {})
                    search_button = parsed.get("search_button", {})
                    
                    print(f"         ✓ Form fields identified:")
                    print(f"            - Job field: {job_field.get('name') or job_field.get('id') or 'N/A'}")
                    print(f"            - Location field: {location_field.get('name') or location_field.get('id') or 'N/A'}")
                    print(f"            - Search button: {search_button.get('selector') or search_button.get('text') or 'N/A'}")
                    
                    filled_any = False
                    
                    # Fill job title field - try multiple selector strategies
                    if job_field:
                        selectors_to_try = []
                        if job_field.get("selector"):
                            selectors_to_try.append(job_field["selector"])
                        if job_field.get("id"):
                            selectors_to_try.append(f"#{job_field['id']}")
                            selectors_to_try.append(f"input[id='{job_field['id']}']")
                        if job_field.get("name"):
                            selectors_to_try.append(f"input[name='{job_field['name']}']")
                        
                        for selector in selectors_to_try:
                            try:
                                field = page.locator(selector).first
                                if await field.count() > 0 and await field.is_visible(timeout=2000):
                                    await field.scroll_into_view_if_needed()
                                    await asyncio.sleep(0.5)
                                    await field.fill(job_title)
                                    await asyncio.sleep(0.5)
                                    filled_any = True
                                    print(f"         ✓ Filled job title field: {selector}")
                                    break
                            except Exception as e:
                                continue
                    
                    # Fill location field - try multiple selector strategies
                    if location_field:
                        selectors_to_try = []
                        if location_field.get("selector"):
                            selectors_to_try.append(location_field["selector"])
                        if location_field.get("id"):
                            selectors_to_try.append(f"#{location_field['id']}")
                            selectors_to_try.append(f"input[id='{location_field['id']}']")
                        if location_field.get("name"):
                            selectors_to_try.append(f"input[name='{location_field['name']}']")
                        
                        for selector in selectors_to_try:
                            try:
                                field = page.locator(selector).first
                                if await field.count() > 0 and await field.is_visible(timeout=2000):
                                    await field.scroll_into_view_if_needed()
                                    await asyncio.sleep(0.5)
                                    await field.fill(location)
                                    await asyncio.sleep(0.5)
                                    filled_any = True
                                    print(f"         ✓ Filled location field: {selector}")
                                    break
                            except Exception as e:
                                continue
                    
                    # Click search button - try multiple strategies
                    if search_button and filled_any:
                        selectors_to_try = []
                        if search_button.get("selector"):
                            selectors_to_try.append(search_button["selector"])
                        if search_button.get("text"):
                            selectors_to_try.append(f"button:has-text('{search_button['text']}')")
                            selectors_to_try.append(f"button:has-text('{search_button['text'].upper()}')")
                            selectors_to_try.append(f"button:has-text('{search_button['text'].lower()}')")
                        
                        # Also try common search button selectors
                        selectors_to_try.extend([
                            'button[type="submit"]',
                            'input[type="submit"]',
                            'button:has-text("Search")',
                            'button:has-text("Find")',
                            'button:has-text("Go")'
                        ])
                        
                        for selector in selectors_to_try:
                            try:
                                button = page.locator(selector).first
                                if await button.count() > 0 and await button.is_visible(timeout=2000):
                                    await button.scroll_into_view_if_needed()
                                    await asyncio.sleep(0.5)
                                    await button.click(timeout=5000)
                                    await asyncio.sleep(3)  # Wait for results
                                    print(f"         ✓ Clicked search button: {selector}")
                                    return True
                            except Exception as e:
                                continue
                        
                        # Fallback: Try pressing Enter on the last filled field
                        if filled_any:
                            try:
                                await page.keyboard.press("Enter")
                                await asyncio.sleep(3)
                                print(f"         ✓ Pressed Enter to submit")
                                return True
                            except:
                                pass
            except Exception as e:
                print(f"      ⚠️  Search form error: {str(e)[:30]}")
        except Exception as e:
            elapsed = time.time() - start_time
            print(f"         ✗ Search form filling failed in {elapsed:.1f}s: {str(e)[:50]}")
        
        elapsed = time.time() - start_time
        if elapsed > 0:
            print(f"         ⚠️  Search form filling completed (unsuccessful) in {elapsed:.1f}s")
        return False
    
    async def _auto_fill_search_form(self, page, job_titles: List[str], locations: List[str]) -> bool:
        """
        Auto-detect and fill search form (wrapper for _find_and_fill_search_form)
        
        Args:
            page: Playwright page object
            job_titles: List of job titles
            locations: List of locations
        
        Returns:
            True if form was filled successfully
        """
        print(f"         🔍 [AUTO-FILL] Checking for search forms on page...")
        try:
            # Check if page has search forms
            forms = page.locator("form, input[type='search'], input[name*='search'], input[name*='job'], input[name*='title'], input[name*='location']")
            form_count = await forms.count()
            
            if form_count == 0:
                print(f"         ℹ️  [AUTO-FILL] No search forms detected on page")
                return False
            
            print(f"         ✓ [AUTO-FILL] Found {form_count} potential form elements")
            
            # Use first job title and location
            if job_titles and locations:
                # Create a temporary browser agent wrapper for the existing method
                # Since _find_and_fill_search_form expects BrowserAgentAsync, we'll use a simpler approach
                job_title = job_titles[0]
                location = locations[0]
                
                # Try to find and fill search inputs directly
                print(f"         🔍 [AUTO-FILL] Attempting to fill: job='{job_title}', location='{location}'")
                
                # Try common selectors for job title
                job_selectors = [
                    "input[name*='job']",
                    "input[name*='title']",
                    "input[name*='keyword']",
                    "input[name*='search']",
                    "input[type='search']",
                    "input[placeholder*='job' i]",
                    "input[placeholder*='title' i]",
                ]
                
                job_filled = False
                for selector in job_selectors:
                    try:
                        field = page.locator(selector).first
                        if await field.count() > 0 and await field.is_visible(timeout=2000):
                            await field.scroll_into_view_if_needed()
                            await asyncio.sleep(0.5)
                            await field.fill(job_title)
                            await asyncio.sleep(0.5)
                            job_filled = True
                            print(f"         ✓ [AUTO-FILL] Filled job title field: {selector}")
                            break
                    except:
                        continue
                
                # Try common selectors for location
                location_selectors = [
                    "input[name*='location']",
                    "input[name*='city']",
                    "input[name*='place']",
                    "input[placeholder*='location' i]",
                    "input[placeholder*='city' i]",
                ]
                
                location_filled = False
                for selector in location_selectors:
                    try:
                        field = page.locator(selector).first
                        if await field.count() > 0 and await field.is_visible(timeout=2000):
                            await field.scroll_into_view_if_needed()
                            await asyncio.sleep(0.5)
                            await field.fill(location)
                            await asyncio.sleep(0.5)
                            location_filled = True
                            print(f"         ✓ [AUTO-FILL] Filled location field: {selector}")
                            break
                    except:
                        continue
                
                # Try to submit the form
                if job_filled or location_filled:
                    # Try to find and click search button
                    search_button_selectors = [
                        "button[type='submit']",
                        "button:has-text('Search')",
                        "button:has-text('Find')",
                        "button:has-text('Go')",
                        "input[type='submit']",
                    ]
                    
                    for selector in search_button_selectors:
                        try:
                            button = page.locator(selector).first
                            if await button.count() > 0 and await button.is_visible(timeout=2000):
                                await button.scroll_into_view_if_needed()
                                await asyncio.sleep(0.5)
                                await button.click(timeout=5000)
                                await asyncio.sleep(2)
                                print(f"         ✓ [AUTO-FILL] Clicked search button: {selector}")
                                return True
                        except:
                            continue
                    
                    # Fallback: Press Enter
                    if job_filled:
                        try:
                            await page.keyboard.press("Enter")
                            await asyncio.sleep(2)
                            print(f"         ✓ [AUTO-FILL] Pressed Enter to submit")
                            return True
                        except:
                            pass
                
                if job_filled or location_filled:
                    print(f"         ⚠️  [AUTO-FILL] Fields filled but couldn't submit form")
                    return False
                else:
                    print(f"         ⚠️  [AUTO-FILL] Could not find or fill search form fields")
                    return False
            else:
                print(f"         ⚠️  [AUTO-FILL] No job titles or locations provided")
                return False
        except Exception as e:
            print(f"         ✗ [AUTO-FILL] Error: {str(e)[:50]}")
            return False
    
    async def _apply_filters(self, page, locations: List[str]) -> bool:
        """
        Apply location filters (dropdowns, checkboxes, etc.)
        
        Args:
            page: Playwright page object
            locations: List of locations to filter by
        
        Returns:
            True if filters were applied
        """
        print(f"         🔍 [FILTERS] Checking for location filters...")
        try:
            # Look for location-related filters
            filter_selectors = [
                "select[name*='location']",
                "select[name*='city']",
                "select[name*='region']",
                "input[type='checkbox'][name*='location']",
                "button:has-text('Remote')",
                "button:has-text('Location')",
            ]
            
            applied = False
            for selector in filter_selectors:
                try:
                    element = page.locator(selector).first
                    if await element.count() > 0 and await element.is_visible(timeout=2000):
                        # Try to interact with it
                        if "select" in selector:
                            # It's a dropdown
                            if "Remote" in locations:
                                # Try to select Remote option
                                try:
                                    await element.select_option(label="Remote")
                                    await asyncio.sleep(1)
                                    print(f"         ✓ [FILTERS] Selected Remote in dropdown")
                                    applied = True
                                except:
                                    pass
                        elif "button" in selector:
                            # It's a button
                            await element.click(timeout=2000)
                            await asyncio.sleep(1)
                            print(f"         ✓ [FILTERS] Clicked filter button")
                            applied = True
                except:
                    continue
            
            if not applied:
                print(f"         ℹ️  [FILTERS] No location filters found or applied")
            
            return applied
        except Exception as e:
            print(f"         ✗ [FILTERS] Error: {str(e)[:50]}")
            return False
    
    async def _apply_filters(self, page):
        """
        Heuristic: Try to click 'Remote' or 'Location' filters if available.
        """
        try:
            # Look for common filter buttons
            remote_filters = page.locator("button:has-text('Remote'), label:has-text('Remote'), a:has-text('Remote')")
            if await remote_filters.count() > 0:
                print("         🔍 Applying 'Remote' filter...")
                await remote_filters.first.click()
                await asyncio.sleep(2)
        except:
            pass
            
    async def _find_matching_jobs_from_list(self, browser_agent: BrowserAgentAsync, job_titles: List[str], locations: List[str]) -> List[Dict[str, Any]]:
        """Use LLM to find matching jobs from a job listing page"""
        print(f"         🔍 Finding matching jobs from job listing page...")
        start_time = time.time()
        # 1. Try Structured Extraction (Fast/Accurate regex)
        try:
            from agents.structured_extractor import StructuredExtractor
            structured_extractor = StructuredExtractor()
            structured_jobs = await structured_extractor.extract_jobs(browser_agent.page, browser_agent.page.url)
            
            if structured_jobs:
                print(f"         ✓ Structured Extractor found {len(structured_jobs)} jobs fast!")
                return structured_jobs
        except Exception as e:
            print(f"         ℹ️  Structured extraction error: {e}")

        # 2. Fallback to LLM Extraction
        try:
            page = browser_agent.page
            print(f"         ⏳ Getting page content...")
            content = await page.locator("body").inner_text()
            print(f"         ✓ Got page content ({len(content)} chars)")
            
            system_prompt = """You are an expert Job Matcher. Analyze job listings and identify matching jobs.
            Your output must be EXCLUSIVELY a JSON object. No preamble, no postamble, no markdown blocks.

            JSON Structure:
            {
              "matching_jobs": [
                {
                  "title": "Job Title",
                  "location": "Job Location",
                  "url": "full URL or relative link"
                }
              ],
              "reasoning": "brief explanation"
            }"""
            
            content_preview = content[:4000] if len(content) > 4000 else content
            
            prompt = f"""Find jobs matching criteria.
            
            Job Titles: {', '.join(job_titles)}
            Locations: {', '.join(locations)}
            
            Page Content To Analyze:
            {content_preview}
            
            Return ONLY the JSON with matching_jobs array."""
            
            try:
                print(f"         ⏳ Calling LLM to match jobs (this may take 10-30 seconds)...")
                match_start = time.time()
                parsed = self.ollama_client.invoke_json(prompt, model=self.navigation_model, system_prompt=system_prompt)
                match_elapsed = time.time() - match_start
                print(f"         ✓ LLM job matching completed in {match_elapsed:.1f}s")
                print(f"         ✓ Parsed job matching results")
                
                if parsed and "matching_jobs" in parsed:
                    jobs = parsed["matching_jobs"]
                    # Ensure all jobs have required fields for Excel export
                    for job in jobs:
                        if "url" not in job or not job["url"]:
                            # Try to construct URL from current page
                            job["url"] = browser_agent.page.url
                        if "company" not in job:
                            job["company"] = ""
                        if "location" not in job:
                            job["location"] = ""
                        if "description" not in job:
                            job["description"] = ""
                    elapsed = time.time() - start_time
                    print(f"         ✓ Found {len(jobs)} matching jobs in {elapsed:.1f}s")
                    return jobs
                else:
                    print(f"         ⚠️  No matching_jobs in LLM response")
            except Exception as e:
                print(f"         ✗ Job matching error: {str(e)[:50]}")
        except Exception as e:
            elapsed = time.time() - start_time
            print(f"         ✗ Job matching failed in {elapsed:.1f}s: {str(e)[:50]}")
        
        elapsed = time.time() - start_time
        print(f"         ⚠️  No matching jobs found (elapsed: {elapsed:.1f}s)")
        return []
    
    async def _extract_jobs_from_job_board(self, browser_agent: BrowserAgentAsync, 
                                          job_titles: List[str], locations: List[str],
                                          is_linkedin: bool = True) -> List[Dict[str, Any]]:
        """
        Extract jobs from LinkedIn or Naukri job listing pages
        
        Args:
            browser_agent: Browser agent instance
            job_titles: Job titles to match
            locations: Locations to match
            is_linkedin: True for LinkedIn, False for Naukri
        
        Returns:
            List of job dictionaries
        """
        try:
            page = browser_agent.page
            
            # Scroll to load all jobs (lazy loading)
            await self._scroll_page_fully(page)
            await asyncio.sleep(2)
            
            # Get page content
            content = await page.locator("body").inner_text()
            
            # Use LLM to extract jobs from job board page
            system_prompt = """You are a job extractor for job board pages (LinkedIn or Naukri).

CRITICAL: Return ONLY valid JSON, no other text.

Extract ALL job listings from the page. Return JSON with:
{"jobs": [{"title": "...", "company": "...", "location": "...", "url": "...", "description": "..."}]}

For each job, provide:
- title: Job title
- company: Company name
- location: Job location
- url: Full URL to job posting (if available, otherwise use current page URL)
- description: Brief job description/requirements"""
            
            content_preview = content[:3000] if len(content) > 3000 else content
            
            prompt = f"""Extract all job listings from this {'LinkedIn' if is_linkedin else 'Naukri'} job search page.

Job Titles to match: {', '.join(job_titles)}
Locations to match: {', '.join(locations)}

Page Content:
{content_preview}

Extract ALL jobs visible on this page. Return JSON with jobs array."""
            
            try:
                print(f"         ⏳ Extracting jobs from {'LinkedIn' if is_linkedin else 'Naukri'} page...")
                parsed = self.ollama_client.invoke_json(prompt, model=self.navigation_model, system_prompt=system_prompt)
                
                if parsed and "jobs" in parsed:
                    jobs = parsed["jobs"]
                    # Ensure all jobs have required fields
                    current_url = page.url
                    for job in jobs:
                        if "url" not in job or not job["url"]:
                            job["url"] = current_url
                        if "company" not in job:
                            job["company"] = ""
                        if "location" not in job:
                            job["location"] = ""
                        if "description" not in job:
                            job["description"] = ""
                    
                    print(f"         ✓ Extracted {len(jobs)} jobs from {'LinkedIn' if is_linkedin else 'Naukri'}")
                    return jobs
            except Exception as e:
                print(f"         ✗ Job extraction error: {str(e)[:50]}")
        
        except Exception as e:
            print(f"         ✗ Failed to extract jobs from job board: {str(e)[:50]}")
        
        return []
    
    async def _scroll_page_fully(self, page):
        """Progressive scrolling until DOM stabilizes (reveals lazy-loaded buttons)"""
        try:
            # Wait for initial load
            await page.wait_for_load_state("domcontentloaded", timeout=30000)
            await asyncio.sleep(1)
            
            previous_height = 0
            repeat_stable = 0
            scroll_attempts = 0
            max_attempts = 20  # Safety limit
            
            print(f"         📜 Progressive scrolling to reveal hidden content...")
            
            while repeat_stable < 2 and scroll_attempts < max_attempts:
                # Get current height
                height = await page.evaluate("document.body.scrollHeight")
                
                if height == previous_height:
                    repeat_stable += 1
                else:
                    repeat_stable = 0
                
                previous_height = height
                
                # Scroll down
                await page.mouse.wheel(0, 2000)
                await asyncio.sleep(1.2)
                
                scroll_attempts += 1
            
            # Scroll back to top
            await page.evaluate("window.scrollTo(0, 0)")
            await asyncio.sleep(0.5)
            
            print(f"         ✓ Scrolling complete (stable after {scroll_attempts} attempts)")
        except Exception as e:
            print(f"         ⚠️  Scrolling warning: {str(e)[:30]}")
    
    async def _try_click_job_button(self, page):
        """Click job section buttons with fuzzy matching (large label list)"""
        job_nav_labels = [
            "view all", "open roles", "openings", "positions",
            "join our team", "jobs at", "career opportunities",
            "explore roles", "search careers", "work with us",
            "we are hiring", "current openings", "job openings",
            "apply now", "submit resume", "engineering jobs",
            "view all jobs", "see openings", "browse jobs",
            "all jobs", "search jobs", "find jobs", "view jobs",
            "open positions", "careers", "job listings", "available jobs"
        ]
        
        for label in job_nav_labels:
            try:
                # Try get_by_text (fuzzy matching)
                el = page.get_by_text(label, exact=False)
                if await el.count() > 0:
                    await el.first.scroll_into_view_if_needed()
                    await el.first.click(timeout=15000)
                    await asyncio.sleep(2)
                    print(f"         ✓ Clicked '{label}' (fuzzy match)")
                    return True
            except:
                pass
            
            try:
                # Try button role
                btn = page.get_by_role("button", name=label, exact=False)
                if await btn.count() > 0:
                    await btn.first.scroll_into_view_if_needed()
                    await btn.first.click(timeout=15000)
                    await asyncio.sleep(2)
                    print(f"         ✓ Clicked '{label}' button")
                    return True
            except:
                pass
            
            try:
                # Try link role
                link = page.get_by_role("link", name=label, exact=False)
                if await link.count() > 0:
                    await link.first.scroll_into_view_if_needed()
                    await link.first.click(timeout=15000)
                    await asyncio.sleep(2)
                    print(f"         ✓ Clicked '{label}' link")
                    return True
            except:
                pass
        
        return False
    
    def _normalize_url(self, url: str) -> str:
        """Normalize URL by removing hash fragments"""
        if "#" in url:
            return url.split("#")[0]
        return url
    
    def _is_hash_only_link(self, url: str, current_url: str) -> bool:
        """Check if URL is just a hash fragment of current page"""
        if "#" not in url:
            return False
        url_base = url.split("#")[0]
        current_base = self._normalize_url(current_url)
        return url_base == current_base or url_base == "" or url_base == current_url
    
    async def extract_jobs_from_url(self, url: str, browser_agent: BrowserAgentAsync,
                                   job_titles: List[str], locations: List[str], 
                                   max_navigation_steps: int = 10) -> List[Dict[str, Any]]:
        """
        Intelligently navigate through a URL to find and extract jobs
        
        Flow:
        1. Navigate to URL
        2. Scroll page fully
        3. Try automatic "View All Jobs" button click
        4. Extract page info (content, links, forms)
        5. Ask LLM: "What should I do next?"
        6. Execute action (click link, fill search, extract jobs)
        7. Repeat until jobs found or max steps reached
        """
        try:
            # Reset visited URLs for this URL extraction session
            session_visited = set()
            previous_url = None
            repeated_page_count = 0
            
            # Navigate to initial URL
            await browser_agent.navigate(url, max_retries=1)
            current_url = browser_agent.page.url
            current_url_normalized = self._normalize_url(current_url)
            
            # Check if page should be skipped (Access Denied, login, CAPTCHA)
            if await browser_agent.should_skip_page():
                print(f"      ⏭ Skipping page (blocked/denied): {url[:60]}...")
                return []
            
            # Scroll page fully before analysis
            print(f"         📜 Scrolling page to load all content...")
            await self._scroll_page_fully(browser_agent.page)
            
            # Try automatic "View All Jobs" button click
            print(f"         🔍 Looking for 'View All Jobs' button...")
            button_clicked = await self._try_click_job_button(browser_agent.page)
            if button_clicked:
                # Wait for page to update
                await asyncio.sleep(3)
                current_url = browser_agent.page.url
                current_url_normalized = self._normalize_url(current_url)
                # Scroll again after button click
                await self._scroll_page_fully(browser_agent.page)
            
            # Mark initial URL as visited
            session_visited.add(current_url_normalized)
            
            # Initialize content hash tracking
            previous_content_hash = None
            current_content_hash = None
            
            # Step-by-step navigation
            step_start_time = time.time()
            for step in range(1, max_navigation_steps + 1):
                step_elapsed = time.time() - step_start_time
                print(f"      [Step {step + 1}/{max_navigation_steps}] Analyzing: {current_url[:60]}... (elapsed: {step_elapsed:.1f}s)")
                
                # Check if we're stuck on same page
                if step >= 3 and previous_url and current_url_normalized == previous_url:
                    print(f"         ⚠️  Stuck on same page for {step} steps, breaking loop")
                    break
                
                previous_url = current_url_normalized
                
                # Check again if page should be skipped (in case navigation led to blocked page)
                if await browser_agent.should_skip_page():
                    print(f"         ⏭ Page blocked/denied, skipping...")
                    break
                
                # Scroll page before extracting info
                await self._scroll_page_fully(browser_agent.page)
                
                # Check if content actually changed (heuristic check)
                content_changed, current_content_hash = await self._check_content_changed(
                    browser_agent.page, previous_content_hash
                )
                if not content_changed and previous_content_hash is not None:
                    print(f"         ⚠️  Content didn't change, breaking loop")
                    repeated_page_count += 1
                    if repeated_page_count >= self.MAX_REPEATED_PAGE:
                        break
                    continue
                previous_content_hash = current_content_hash
                
                # Extract page information
                page_info = await self._extract_page_info(browser_agent, current_url)
                if not page_info["success"]:
                    print(f"         ✗ Failed to extract page info")
                    break
                
                # Check if page content indicates blocking
                content_lower = page_info["content"].lower()
                if any(indicator in content_lower for indicator in [
                    "access denied", "you don't have permission", "blocked", 
                    "forbidden", "403", "errors.edgesuite.net", "reference #"
                ]):
                    print(f"         ⏭ Access denied/blocked page detected")
                    break
                
                # Decision-First Flow: Skip heuristics and ask LLM directly
                print(f"         🤖 [LLM] Asking LLM (Deepseek) for navigation decision...")
                llm_start_time = time.time()
                action = await self._llm_decide_next_action(page_info, job_titles, locations, session_visited)
                llm_elapsed = time.time() - llm_start_time
                action_type = action.get("action", "skip")
                target = action.get("target", "")
                confidence = action.get("confidence", 0.0)
                
                print(f"         → [LLM] Decision received in {llm_elapsed:.1f}s: {action_type} (confidence: {confidence:.2f}) - {action.get('reasoning', '')[:50]}")
                
                if action_type == "extract_jobs":
                    print(f"         ✅ [LLM] Extracting jobs as requested...")
                    
                    # Special cases for job boards
                    is_job_board = any(b in current_url for b in ["linkedin.com", "naukri.com", "indeed.com"])
                    if is_job_board:
                        matching_jobs = await self._extract_jobs_from_job_board(
                            browser_agent, job_titles, locations, "linkedin.com" in current_url
                        )
                        if matching_jobs: return matching_jobs
                    
                    # Regular extraction
                    matching_jobs = await self._find_matching_jobs_from_list(browser_agent, job_titles, locations)
                    if matching_jobs: return matching_jobs
                    
                    # Fallback extraction
                    try:
                        jobs_res = self.job_extractor.extract_jobs(page_info["content"], current_url)
                        jobs = jobs_res.get("jobs", [])
                        if jobs: return jobs
                    except Exception as e:
                        print(f"         ⚠️  Fallback failed: {e}")
                
                elif action_type == "click_link" and confidence >= 0.6:
                    # Click a link to navigate
                    link_url = target
                    if not link_url:
                        # Try to find link from page_info (skip hash-only and visited)
                        if page_info["links"]:
                            for link in page_info["links"][:30]:
                                link_url_candidate = link.get("url", "")
                                # Skip hash-only links
                                if self._is_hash_only_link(link_url_candidate, current_url):
                                    continue
                                # Skip already visited
                                link_normalized = self._normalize_url(link_url_candidate)
                                if link_normalized in session_visited:
                                    continue
                                # Prefer job-related links
                                link_text_lower = link.get("text", "").lower()
                                if any(keyword in link_text_lower for keyword in ["job", "career", "position", "opening", "apply", "vacancy", "hiring"]):
                                    link_url = link_url_candidate
                                    break
                    
                    if link_url:
                        # Normalize URL to check for duplicates
                        link_normalized = self._normalize_url(link_url)
                        
                        # Check if already visited
                        if link_normalized in session_visited:
                            print(f"         ⏭ Skipping already visited link: {link_url[:60]}...")
                            repeated_page_count += 1
                            if repeated_page_count >= self.MAX_REPEATED_PAGE:
                                print(f"         ✗ Too many repeated pages, breaking loop")
                                break
                            continue
                        
                        # Check if it's a hash-only link
                        if self._is_hash_only_link(link_url, current_url):
                            print(f"         ⏭ Skipping hash-only link: {link_url[:60]}...")
                            repeated_page_count += 1
                            if repeated_page_count >= self.MAX_REPEATED_PAGE:
                                print(f"         ✗ Too many hash links, breaking loop")
                                break
                            continue
                        
                        print(f"         → Clicking link: {link_url[:60]}...")
                        try:
                            previous_url_before_nav = current_url_normalized
                            await browser_agent.navigate(link_url, max_retries=1)
                            new_url = browser_agent.page.url
                            new_url_normalized = self._normalize_url(new_url)
                            
                            # Check if page actually changed
                            if new_url_normalized == previous_url_before_nav:
                                print(f"         ⚠️  Page didn't change after navigation, breaking loop")
                                repeated_page_count += 1
                                if repeated_page_count >= self.MAX_REPEATED_PAGE:
                                    print(f"         ✗ Stuck on same page, breaking loop")
                                    break
                                continue
                            
                            # Mark as visited
                            session_visited.add(link_normalized)
                            session_visited.add(new_url_normalized)
                            current_url = new_url
                            current_url_normalized = new_url_normalized
                            repeated_page_count = 0  # Reset counter on successful navigation
                            
                            # Scroll and try button click again
                            await self._scroll_page_fully(browser_agent.page)
                            await self._try_click_job_button(browser_agent.page)
                            await asyncio.sleep(2)
                            continue
                        except Exception as e:
                            print(f"         ✗ Failed to navigate: {str(e)[:30]}")
                            repeated_page_count += 1
                            if repeated_page_count >= self.MAX_REPEATED_PAGE:
                                break
                            continue
                    else:
                        print(f"         ✗ No valid link found (all hash-only or visited)")
                        repeated_page_count += 1
                        if repeated_page_count >= self.MAX_REPEATED_PAGE:
                            break
                        continue
                
                elif action_type == "fill_search" and confidence >= 0.6:
                    # Fill search form
                    print(f"         🔍 Filling search form...")
                    if job_titles and locations:
                        success = await self._find_and_fill_search_form(
                            browser_agent,
                            job_titles[0],
                            locations[0]
                        )
                        if success:
                            current_url = browser_agent.page.url
                            await asyncio.sleep(2)
                            continue
                        else:
                            print(f"         ✗ Failed to fill search form")
                            break
                    else:
                        break
                
                else:  # skip or low confidence
                    print(f"         ✗ Skipping page (reason: {action.get('reasoning', 'low confidence')[:50]})")
                    break
            
            # If we exhausted steps without finding jobs
            return []
        
        except Exception as e:
            print(f"      ⚠️  Extraction error: {str(e)[:50]}")
            return []
    

    async def _auto_fill_search_form(self, page, job_titles: List[str], locations: List[str]):
        """
        Heuristic: Find and fill job search forms automatically using first available title/location.
        """
        try:
            job_title = job_titles[0] if job_titles else "Software Engineer"
            location = locations[0] if locations else "Remote"
            
            # Common search inputs - robust selectors
            keyword_selectors = [
                "input[name*='key']", "input[name*='q']", "input[name*='search']", 
                "input[aria-label*='Search']", "input[placeholder*='Job']",
                "input[placeholder*='Search']", "input[id*='search']",
                "input[type='search']", "input[class*='search']"
            ]
            
            location_selectors = [
                "input[name*='loc']", "input[name*='where']", 
                "input[aria-label*='Location']", "input[placeholder*='City']",
                "input[placeholder*='Location']", "input[id*='location']",
                "input[class*='location']"
            ]
            
            form_filled = False
            
            # Try keyword input
            for selector in keyword_selectors:
                if await page.locator(selector).count() > 0:
                    try:
                        if await page.locator(selector).first.is_visible():
                            print(f"         ✍️  Auto-filling keyword '{job_title}' into {selector}...")
                            await page.locator(selector).first.fill(job_title)
                            form_filled = True
                            break
                    except:
                        continue
            
            # Try location input
            for selector in location_selectors:
                if await page.locator(selector).count() > 0:
                    try:
                        if await page.locator(selector).first.is_visible():
                            print(f"         ✍️  Auto-filling location '{location}' into {selector}...")
                            await page.locator(selector).first.fill(location)
                            break
                    except:
                        continue
            
            if form_filled:
                # Submit (Press Enter usually works)
                print("         ↵  Submitting search form...")
                await page.keyboard.press("Enter")
                await asyncio.sleep(4) # Wait for results
                return True
                
        except Exception as e:
            print(f"         ⚠️  Auto-fill failed: {e}")
            
        return False

    async def _apply_filters(self, page, locations: List[str] = None):
        """
        Heuristic: Try to click 'Remote' or 'Location' filters if available.
        """
        try:
            # Look for common filter buttons
            remote_filters = page.locator("button:has-text('Remote'), label:has-text('Remote'), a:has-text('Remote')")
            if await remote_filters.count() > 0:
                if await remote_filters.first.is_visible():
                    print("         🔍 Applying 'Remote' filter...")
                    await remote_filters.first.click()
                    await asyncio.sleep(2)
                    return True
        except:
            pass
        return False

    async def extract_jobs_batch(self, urls: List[str], browser_agent: BrowserAgentAsync,
                                job_titles: List[str], locations: List[str], 
                                batch_size: int = 1) -> List[Dict[str, Any]]:
        """
        Process URLs one by one with intelligent navigation
        
        Args:
            urls: List of URLs to process
            browser_agent: Browser agent instance
            job_titles: Job titles to match
            locations: Locations to match
            batch_size: Always 1 (process one at a time for intelligent navigation)
            
        Returns:
            List of job dictionaries
        """
        all_jobs = []
        
        # Process URLs one at a time (not in parallel) for intelligent navigation
        for url_idx, url in enumerate(urls[:100], 1):  # Increased limit for exhaustive search
            print(f"   [{url_idx}/100] Processing: {url[:60]}...")
            
            try:
                jobs = await self.extract_jobs_from_url(url, browser_agent, job_titles, locations)
                if jobs:
                    print(f"      ✓ Extracted {len(jobs)} job(s) from {url[:50]}")
                    all_jobs.extend(jobs)
                else:
                    print(f"      ⚠️  No jobs found")
            except Exception as e:
                print(f"      ✗ Error: {str(e)[:50]}")
                continue
        
        return all_jobs
