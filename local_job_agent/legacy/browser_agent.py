"""
Browser Agent - Handles browser automation using Playwright
"""
import random
import time
from typing import Dict, Any, Optional, List
from playwright.sync_api import sync_playwright, Page, Browser, BrowserContext
from urllib.parse import urljoin, urlparse
from agent.vpn_proxy_manager import VPNProxyManager


class BrowserAgent:
    """
    Handles browser automation with human-like behavior
    """
    
    def __init__(self, headless: bool = False, slow_mo: int = 100, timeout: int = 30000, vpn_config: Optional[Dict[str, Any]] = None):
        """
        Initialize browser agent
        
        Args:
            headless: Run browser in headless mode
            slow_mo: Slow down operations by milliseconds
            timeout: Default timeout for operations
            vpn_config: VPN/proxy configuration
        """
        self.headless = headless
        self.slow_mo = slow_mo
        self.timeout = timeout
        self.playwright = None
        self.browser: Optional[Browser] = None
        self.context: Optional[BrowserContext] = None
        self.page: Optional[Page] = None
        self.vpn_manager = VPNProxyManager(vpn_config or {}) if vpn_config else None
    
    def start(self):
        """Start browser and create context with VPN/proxy if configured"""
        # Connect VPN/proxy before starting browser
        if self.vpn_manager:
            self.vpn_manager.connect()
            time.sleep(5)  # Wait for connection to stabilize
        
        self.playwright = sync_playwright().start()
        
        # Get proxy config if available
        proxy_config = self.vpn_manager.get_proxy_config() if self.vpn_manager else None
        
        # Launch browser with anti-detection args (Cloudflare bypass)
        launch_args = [
            "--disable-blink-features=AutomationControlled",
            "--disable-dev-shm-usage",
            "--no-sandbox",
            "--disable-setuid-sandbox",
            "--disable-web-security",
            "--disable-features=IsolateOrigins,site-per-process"
        ]
        
        self.browser = self.playwright.chromium.launch(
            headless=self.headless,
            slow_mo=self.slow_mo,
            args=launch_args
        )
        
        # Create context with proxy and realistic settings
        context_options = {
            "viewport": {"width": 1920, "height": 1080},
            "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "locale": "en-US",
            "timezone_id": "America/New_York",
            "permissions": ["geolocation"],
            "geolocation": {"latitude": 40.7128, "longitude": -74.0060},
            "color_scheme": "light"
        }
        
        if proxy_config:
            context_options["proxy"] = proxy_config
        
        self.context = self.browser.new_context(**context_options)
        
        # Add stealth scripts to avoid Cloudflare detection
        self.context.add_init_script("""
            Object.defineProperty(navigator, 'webdriver', {
                get: () => undefined
            });
            window.chrome = { runtime: {} };
            Object.defineProperty(navigator, 'plugins', {
                get: () => [1, 2, 3, 4, 5]
            });
            Object.defineProperty(navigator, 'languages', {
                get: () => ['en-US', 'en']
            });
        """)
        
        self.page = self.context.new_page()
        self.page.set_default_timeout(self.timeout)
    
    def stop(self):
        """Stop browser and cleanup"""
        if self.context:
            self.context.close()
        if self.browser:
            self.browser.close()
        if self.playwright:
            self.playwright.stop()
        if self.vpn_manager:
            self.vpn_manager.disconnect()
    
    def navigate(self, url: str, max_retries: int = 3):
        """
        Navigate to URL with retries and human-like delay
        
        Args:
            url: URL to navigate to
            max_retries: Maximum number of retry attempts
        """
        for attempt in range(max_retries):
            try:
                # Use domcontentloaded for faster loading, then wait for networkidle
                self.page.goto(url, wait_until="domcontentloaded", timeout=90000)  # 90s timeout
                
                # Wait for network to be idle (but with shorter timeout)
                try:
                    self.page.wait_for_load_state("networkidle", timeout=30000)
                except:
                    # If networkidle times out, continue anyway (page may be loaded)
                    pass
                
                # Human-like delay
                self._human_delay(random.uniform(1, 5))
                return
            except Exception as e:
                if attempt == max_retries - 1:
                    # Last attempt failed
                    raise e
                # Wait before retry with exponential backoff
                wait_time = (attempt + 1) * 5
                print(f"Navigation failed, retrying in {wait_time}s... (attempt {attempt + 1}/{max_retries})")
                time.sleep(wait_time)
                
                # Rotate IP if VPN is configured
                if self.vpn_manager and attempt > 0:
                    self.vpn_manager.rotate_ip()
                    time.sleep(5)
    
    def should_skip_page(self) -> bool:
        """
        Check if page should be skipped (login or CAPTCHA detected)
        
        Returns:
            True if page should be skipped
        """
        try:
            # Check for login indicators
            login_selectors = [
                'input[type="email"]',
                'a[href*="login"]',
                'a[href*="signin"]',
                'button:has-text("Sign in")',
                'button:has-text("Login")',
                '[data-testid*="login"]',
                '[data-testid*="signin"]'
            ]
            
            for selector in login_selectors:
                try:
                    element = self.page.locator(selector).first
                    if element.count() > 0 and element.is_visible(timeout=1000):
                        return True  # Login page detected
                except:
                    continue
            
            # Check for CAPTCHA
            captcha_selectors = [
                'iframe[src*="captcha"]',
                'iframe[src*="recaptcha"]',
                'iframe[src*="hcaptcha"]',
                'text=CAPTCHA',
                '[class*="captcha"]',
                '[id*="captcha"]'
            ]
            
            for selector in captcha_selectors:
                try:
                    element = self.page.locator(selector).first
                    if element.count() > 0:
                        return True  # CAPTCHA detected
                except:
                    continue
            
            # Also check page text for login indicators
            try:
                page_text = self.page.locator("body").inner_text(timeout=2000).lower()
                if any(phrase in page_text for phrase in ["sign in", "log in", "login required", "create account"]):
                    # Check if login is prominent (appears early in text)
                    if page_text.find("sign in") < 500 or page_text.find("log in") < 500:
                        return True
            except:
                pass
            
            return False
        except:
            return False
    
    def is_job_board_login(self) -> bool:
        """
        Detect if page is a job board login page (alias for should_skip_page)
        
        Returns:
            True if login page detected
        """
        return self.should_skip_page()
    
    def get_page_content(self, url: str) -> str:
        """
        Get text content from a page with retry logic and skip detection
        
        Args:
            url: URL to visit
            
        Returns:
            Page text content (empty string if skipped)
        """
        max_retries = 3
        for attempt in range(max_retries):
            try:
                # Navigate with retry logic
                self.navigate(url, max_retries=1)
                
                # Wait for domcontentloaded
                try:
                    self.page.wait_for_load_state("domcontentloaded", timeout=20000)
                except:
                    pass
                
                # Check if page should be skipped (login or CAPTCHA)
                if self.should_skip_page():
                    print(f"⏭ Skipping page (login or captcha detected): {url[:60]}")
                    return ""
                
                # Wait for network to be idle (but with shorter timeout)
                try:
                    self.page.wait_for_load_state("networkidle", timeout=30000)
                except:
                    # If networkidle times out, continue anyway
                    pass
                
                # Additional wait for dynamic content
                self.page.wait_for_timeout(random.uniform(2, 4))
                
                # Scroll to trigger lazy loading (human-like behavior)
                self.page.evaluate("window.scrollTo(0, document.body.scrollHeight / 3)")
                self.page.wait_for_timeout(random.uniform(1, 2))
                self.page.evaluate("window.scrollTo(0, document.body.scrollHeight / 2)")
                self.page.wait_for_timeout(random.uniform(1, 2))
                
                # Try to get main content (preferred)
                try:
                    main_content = self.page.locator("main, article, [role='main'], .main-content, #main-content").first
                    if main_content.count() > 0:
                        text = main_content.inner_text(timeout=10000)
                        if text and len(text) > 100:
                            return text
                except:
                    pass
                
                # Fallback: get body text
                try:
                    body_text = self.page.locator("body").inner_text(timeout=10000)
                    if body_text and len(body_text) > 100:
                        return body_text
                except:
                    pass
                
                # Last resort: get page HTML
                html_content = self.page.content()
                if html_content and len(html_content) > 500:
                    return html_content
                
                # If we get here, content is too short
                if attempt < max_retries - 1:
                    time.sleep(5)
                    continue
                else:
                    return ""
                    
            except Exception as e:
                if attempt < max_retries - 1:
                    print(f"Error getting page content (attempt {attempt + 1}/{max_retries}): {e}")
                    time.sleep(5)
                    # Rotate IP if VPN is configured
                    if self.vpn_manager and attempt > 0:
                        self.vpn_manager.rotate_ip()
                        time.sleep(5)
                else:
                    print(f"Error getting page content from {url}: {e}")
                    return ""
        
        return ""
    
    def find_job_listing_links(self, base_url: str, ollama_client=None, decision_tracker=None) -> List[str]:
        """
        Use LLM to find links to job listing pages from a career page
        Logs decisions for later analysis to extract hard-coded rules
        
        Args:
            base_url: Base URL of the career page
            ollama_client: Ollama client for LLM decisions (optional)
            decision_tracker: Decision tracker for logging (optional)
            
        Returns:
            List of job listing URLs found
        """
        from urllib.parse import urljoin, urlparse
        
        job_listing_urls = []
        
        try:
            # First, collect all links from the page
            all_links = []
            try:
                link_elements = self.page.locator("a[href]").all()
                for link in link_elements[:100]:  # Check first 100 links
                    try:
                        href = link.get_attribute("href")
                        text = link.inner_text()[:100] if link.count() > 0 else ""
                        if href:
                            full_url = urljoin(base_url, href)
                            all_links.append({
                                "url": full_url,
                                "text": text.strip(),
                                "href": href
                            })
                    except:
                        continue
            except:
                pass
            
            if not all_links:
                return []
            
            # Use LLM to determine which links are job listing pages
            if ollama_client and len(all_links) > 0:
                system_prompt = """You are a link classifier. Determine which links on a career page lead to job listing pages.

Return JSON with:
- job_listing_urls: list of URLs that are job listing pages
- reasoning: brief explanation for each URL selected"""
                
                links_preview = "\n".join([f"- {link['text']}: {link['url']}" for link in all_links[:30]])
                
                prompt = f"""Analyze these links from a career page and identify which ones lead to job listing pages:

Base URL: {base_url}

Links found:
{links_preview}

Which links are job listing pages? Look for:
- Links to pages with job listings (e.g., /jobs, /careers/list, /openings)
- Links with text like "View Jobs", "Browse Jobs", "Open Positions"
- Links that would contain actual job postings

Return JSON with job_listing_urls (list of URLs) and reasoning."""
                
                try:
                    response = ollama_client.invoke(prompt, model="llama3.2:3b", system_prompt=system_prompt)
                    
                    # Parse JSON response
                    import json
                    import re
                    parsed = None
                    try:
                        parsed = json.loads(response)
                    except json.JSONDecodeError:
                        m = re.search(r'\{.*\}', response, re.S)
                        if m:
                            try:
                                parsed = json.loads(m.group(0))
                            except:
                                parsed = None
                    
                    if parsed and "job_listing_urls" in parsed:
                        llm_urls = parsed["job_listing_urls"]
                        if isinstance(llm_urls, list):
                            # Match LLM URLs with actual links
                            for llm_url in llm_urls:
                                for link in all_links:
                                    if llm_url in link["url"] or link["url"] in llm_url:
                                        if link["url"] not in job_listing_urls:
                                            job_listing_urls.append(link["url"])
                            
                            # Log decision
                            if decision_tracker:
                                decision_tracker.log_decision(
                                    decision_type="job_listing_link",
                                    input_data={
                                        "base_url": base_url,
                                        "total_links": len(all_links),
                                        "links_preview": links_preview[:500]
                                    },
                                    llm_output=parsed,
                                    final_decision=job_listing_urls,
                                    context={
                                        "found_count": len(job_listing_urls)
                                    }
                                )
                except Exception as e:
                    print(f"Error in LLM link classification: {e}")
            
            # Fallback to pattern matching if LLM fails or not available
            if not job_listing_urls:
                job_url_patterns = [
                    "/jobs", "/careers/list", "/careers/jobs", "/openings",
                    "/careers/positions", "/careers/opportunities", "/job-listings",
                    "/careers/search", "/jobs/search", "/positions"
                ]
                
                job_link_texts = [
                    "view jobs", "browse jobs", "open positions", "see all jobs",
                    "search jobs", "find jobs", "job openings", "current openings"
                ]
                
                for link in all_links:
                    url_lower = link["url"].lower()
                    text_lower = link["text"].lower()
                    
                    # Check URL pattern
                    if any(pattern in url_lower for pattern in job_url_patterns):
                        if link["url"] not in job_listing_urls and link["url"] != base_url:
                            job_listing_urls.append(link["url"])
                    # Check link text
                    elif any(text in text_lower for text in job_link_texts):
                        if link["url"] not in job_listing_urls and link["url"] != base_url:
                            job_listing_urls.append(link["url"])
            
            return list(set(job_listing_urls))
            
        except Exception as e:
            print(f"Error finding job listing links: {e}")
            return []
    
    def search_duckduckgo(self, query: str, max_results: int = 10) -> List[str]:
        """
        Search DuckDuckGo and return result URLs
        
        Args:
            query: Search query
            max_results: Maximum number of results to return
            
        Returns:
            List of result URLs
        """
        import urllib.parse
        # Use regular DuckDuckGo (not HTML version)
        encoded_query = urllib.parse.quote_plus(query)
        search_url = f"https://duckduckgo.com/?q={encoded_query}"
        
        try:
            self.navigate(search_url)
            
            # Wait for search results to load - try multiple strategies
            try:
                # Wait for result container
                self.page.wait_for_selector("article, .result, [data-testid='result']", timeout=5000)
            except:
                pass
            
            # Additional wait for dynamic content
            self.page.wait_for_timeout(3000)
            
            # Scroll to load more results (human-like behavior)
            self.page.evaluate("window.scrollTo(0, document.body.scrollHeight / 3)")
            self.page.wait_for_timeout(1000)
            
            urls = []
            seen_urls = set()
            
            # Try multiple selectors for DuckDuckGo results (in order of preference)
            selectors = [
                "a[data-testid='result-title-a']",  # Modern DuckDuckGo
                "article a[href^='http']",  # Article links (most reliable)
                "a.result__a",  # HTML version
                "a.result-link",  # Alternative
                ".result a[href^='http']",  # Generic result links
                "[data-testid='result'] a[href^='http']",  # Result container links
            ]
            
            for selector in selectors:
                try:
                    # Wait for selector to be available
                    self.page.wait_for_selector(selector, timeout=2000, state="attached")
                    result_links = self.page.locator(selector).all()
                    
                    if result_links:
                        for link in result_links:
                            if len(urls) >= max_results:
                                break
                            try:
                                # Scroll element into view before getting attribute
                                link.scroll_into_view_if_needed()
                                
                                url = link.get_attribute("href")
                                if url:
                                    # Handle DuckDuckGo redirect URLs
                                    if url.startswith("http"):
                                        # Skip DuckDuckGo internal links
                                        if "duckduckgo.com" not in url.lower():
                                            # Normalize URL (remove tracking params)
                                            clean_url = url.split('?')[0].split('#')[0]
                                            if clean_url not in seen_urls:
                                                seen_urls.add(clean_url)
                                                urls.append(clean_url)
                            except Exception as e:
                                continue
                        
                        if urls:
                            break  # Found results with this selector
                except Exception as e:
                    continue
            
            # Fallback: If still no results, try getting all external links on page
            if not urls:
                try:
                    all_links = self.page.locator("a[href^='http']").all()
                    for link in all_links[:max_results * 3]:
                        if len(urls) >= max_results:
                            break
                        try:
                            url = link.get_attribute("href")
                            if url and "duckduckgo.com" not in url.lower():
                                clean_url = url.split('?')[0].split('#')[0]
                                if clean_url not in seen_urls:
                                    # Skip app stores, social media, and other non-career sites
                                    skip_domains = [
                                        "apps.apple.com", "play.google.com", "facebook.com", 
                                        "twitter.com", "linkedin.com", "youtube.com", "instagram.com",
                                        "reddit.com", "github.com", "stackoverflow.com", "wikipedia.org"
                                    ]
                                    if not any(skip in clean_url.lower() for skip in skip_domains):
                                        # Check if it looks like a real website
                                        if any(domain in clean_url for domain in [".com", ".org", ".net", ".io", ".in", ".co", ".ai", ".dev"]):
                                            seen_urls.add(clean_url)
                                            urls.append(clean_url)
                        except:
                            continue
                except:
                    pass
            
            return urls[:max_results]
        except Exception as e:
            print(f"Error in DuckDuckGo search: {e}")
            import traceback
            traceback.print_exc()
            return []
    
    def search_brave(self, query: str, max_results: int = 10) -> List[str]:
        """
        Search Brave and return result URLs
        
        Args:
            query: Search query
            max_results: Maximum number of results to return
            
        Returns:
            List of result URLs
        """
        search_url = f"https://search.brave.com/search?q={query.replace(' ', '+')}"
        self.navigate(search_url)
        
        urls = []
        try:
            # Brave search results
            result_links = self.page.locator("a[data-testid='result-title-a']").all()
            for link in result_links[:max_results]:
                try:
                    url = link.get_attribute("href")
                    if url and url.startswith("http"):
                        urls.append(url)
                except:
                    continue
        except Exception as e:
            print(f"Error extracting search results: {e}")
        
        return urls
    
    def fill_form_field(self, label: str, value: str, field_type: str = "text"):
        """
        Fill a form field by label
        
        Args:
            label: Field label
            value: Value to fill
            field_type: Type of field (text, textarea, select)
        """
        try:
            # Try by label
            field = self.page.get_by_label(label, exact=False)
            if field.count() > 0:
                if field_type == "textarea":
                    field.fill(value)
                elif field_type == "select":
                    field.select_option(value)
                else:
                    field.fill(value)
                self._human_delay(0.5, 1.5)
                return True
        except:
            pass
        
        # Try by placeholder
        try:
            field = self.page.get_by_placeholder(label, exact=False)
            if field.count() > 0:
                field.fill(value)
                self._human_delay(0.5, 1.5)
                return True
        except:
            pass
        
        return False
    
    def click_button(self, text: str, exact: bool = False):
        """
        Click a button by text (improved with scrolling and waiting)
        
        Args:
            text: Button text
            exact: Whether to match exactly
        """
        try:
            button = self.page.get_by_role("button", name=text, exact=exact)
            if button.count() > 0:
                # Scroll into view
                button.scroll_into_view_if_needed()
                self._human_delay(0.3, 0.8)
                
                # Wait for button to be visible and enabled
                button.wait_for(state="visible", timeout=2000)
                
                # Try normal click first
                try:
                    button.click(timeout=2000)
                except:
                    # Fallback to JavaScript click
                    button.evaluate("element => element.click()")
                
                self._human_delay()
                return True
        except:
            pass
        
        # Try by link
        try:
            link = self.page.get_by_role("link", name=text, exact=exact)
            if link.count() > 0:
                link.scroll_into_view_if_needed()
                self._human_delay(0.3, 0.8)
                link.wait_for(state="visible", timeout=2000)
                link.click(timeout=2000)
                self._human_delay()
                return True
        except:
            pass
        
        return False
    
    def upload_file(self, file_path: str, label: str = "resume"):
        """
        Upload a file
        
        Args:
            file_path: Path to file
            label: Label or input name
        """
        try:
            # Try file input by label
            file_input = self.page.get_by_label(label, exact=False)
            if file_input.count() > 0:
                file_input.set_input_files(file_path)
                self._human_delay()
                return True
        except:
            pass
        
        # Try by input type
        try:
            file_input = self.page.locator('input[type="file"]').first
            if file_input.count() > 0:
                file_input.set_input_files(file_path)
                self._human_delay()
                return True
        except:
            pass
        
        return False
    
    def apply_to_job(self, job_url: str, application_content: Dict[str, Any], resume_path: str) -> Dict[str, Any]:
        """
        Apply to a job using the application content
        
        Args:
            job_url: URL of the job posting
            application_content: Generated application content
            resume_path: Path to resume PDF
            
        Returns:
            Dictionary with application result:
            {
                "status": "submitted" | "failed" | "skipped",
                "reason": str,
                "timestamp": str
            }
        """
        try:
            self.navigate(job_url)
            
            # Auto-skip conditions
            # Check for CAPTCHA
            if self._has_captcha():
                return {
                    "status": "skipped",
                    "reason": "CAPTCHA detected",
                    "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S")
                }
            
            # Check for login required
            page_text = self.page.locator("body").inner_text().lower()
            if any(phrase in page_text for phrase in ["sign in", "log in", "login required", "create account"]):
                return {
                    "status": "skipped",
                    "reason": "Login required",
                    "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S")
                }
            
            # Check for external ATS redirect
            current_url = self.page.url
            if any(ats in current_url.lower() for ats in ["workday", "successfactors", "oraclecloud", "icims", "greenhouse"]):
                return {
                    "status": "skipped",
                    "reason": "External ATS redirect detected",
                    "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S")
                }
            
            # Try to find and click Apply button
            apply_clicked = False
            for apply_text in ["Apply", "Apply Now", "Submit Application", "Apply for this job"]:
                if self.click_button(apply_text):
                    apply_clicked = True
                    break
            
            if not apply_clicked:
                return {
                    "status": "failed",
                    "reason": "Could not find Apply button",
                    "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S")
                }
            
            self._human_delay(1, 2)
            
            # Fill form fields
            form_answers = application_content.get("form_answers", {})
            for field_name, value in form_answers.items():
                self.fill_form_field(field_name, str(value))
            
            # Upload resume
            if resume_path:
                self.upload_file(resume_path, "resume")
            
            # Scroll to simulate human behavior
            self._scroll_page()
            
            # Try to submit
            submitted = False
            for submit_text in ["Submit", "Send", "Apply", "Submit Application"]:
                if self.click_button(submit_text):
                    submitted = True
                    break
            
            if submitted:
                self._human_delay(2, 4)
                return {
                    "status": "submitted",
                    "reason": "Application submitted successfully",
                    "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S")
                }
            else:
                return {
                    "status": "failed",
                    "reason": "Could not submit application",
                    "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S")
                }
        
        except Exception as e:
            return {
                "status": "failed",
                "reason": f"Error during application: {str(e)}",
                "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S")
            }
    
    def _has_captcha(self) -> bool:
        """Check if page has CAPTCHA"""
        captcha_indicators = [
            "captcha",
            "recaptcha",
            "hcaptcha",
            "cloudflare"
        ]
        page_text = self.page.locator("body").inner_text().lower()
        return any(indicator in page_text for indicator in captcha_indicators)
    
    def _scroll_page(self):
        """Scroll page to simulate human behavior"""
        try:
            # Random scroll
            scroll_amount = random.randint(300, 800)
            self.page.evaluate(f"window.scrollBy(0, {scroll_amount})")
            self._human_delay(0.5, 1.0)
        except:
            pass
    
    def _human_delay(self, min_seconds: float = 1.0, max_seconds: float = 3.0):
        """
        Add random human-like delay
        
        Args:
            min_seconds: Minimum delay in seconds
            max_seconds: Maximum delay in seconds
        """
        delay = random.uniform(min_seconds, max_seconds)
        time.sleep(delay)

