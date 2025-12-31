"""
Browser Agent (Async) - Handles browser automation using Playwright Async API
"""
import random
import time
import asyncio
from typing import Dict, Any, Optional, List
from playwright.async_api import async_playwright, Page, Browser, BrowserContext
from urllib.parse import urljoin, urlparse
from agent.vpn_proxy_manager import VPNProxyManager
from agent.session_manager import SessionManager


class BrowserAgentAsync:
    """
    Handles browser automation with human-like behavior (Async version)
    """
    
    def __init__(self, headless: bool = False, chrome_debugging_port: int = 9222, 
                 use_existing_chrome: bool = False, slow_mo: int = 100, timeout: int = 60000, 
                 network_idle_timeout: int = 45000, stealth_mode: bool = True,
                 user_agent: Optional[str] = None, vpn_config: Optional[Dict[str, Any]] = None,
                 proxy_config: Optional[Dict[str, Any]] = None):
        """
        Initialize browser agent
        
        Args:
            headless: Run browser in headless mode
            chrome_debugging_port: Port for Chrome DevTools Protocol (default 9222)
            use_existing_chrome: Whether to connect to existing Chrome instance
            slow_mo: Slow down operations by milliseconds
            timeout: Default timeout for navigation operations (ms)
            network_idle_timeout: Timeout for network idle state (ms)
            stealth_mode: Enable stealth/anti-detection features
            user_agent: Custom user agent string (None = use default)
            vpn_config: VPN/proxy configuration
            proxy_config: Direct proxy configuration from config.json
        """
        self.headless = headless
        self.chrome_debugging_port = chrome_debugging_port
        self.use_existing_chrome = use_existing_chrome
        self.slow_mo = slow_mo
        self.timeout = timeout
        self.network_idle_timeout = network_idle_timeout
        self.stealth_mode = stealth_mode
        self.user_agent = user_agent
        self.playwright = None
        self.browser: Optional[Browser] = None
        self.context: Optional[BrowserContext] = None
        self.page: Optional[Page] = None
        self.vpn_manager = VPNProxyManager(vpn_config or {}) if vpn_config else None
        self.proxy_config = proxy_config or {}
        self.session_manager = SessionManager()
    
    async def start(self):
        """Start browser and create context with VPN/proxy if configured"""
        # VPN/Proxy should be configured at browser level only
        # If VPN manager exists, get proxy config for browser launch
        proxy_config = None
        if self.vpn_manager:
            # Option 1: Use VPN manager's proxy config
            proxy_config = self.vpn_manager.get_proxy_config()
        elif self.proxy_config.get("enabled"):
            # Option 2: Direct proxy config
            print(f"   🛡️  Using Proxy: {self.proxy_config.get('server')}")
            proxy_config = {"server": self.proxy_config.get("server")}
            if self.proxy_config.get("username"):
                proxy_config["username"] = self.proxy_config.get("username")
            if self.proxy_config.get("password"):
                proxy_config["password"] = self.proxy_config.get("password")
        
        if self.use_existing_chrome:
            try:
                print(f"   🔌 Connecting to existing Chrome on port {self.chrome_debugging_port}...")
                self.playwright = await async_playwright().start()
                self.browser = await self.playwright.chromium.connect_over_cdp(f"http://localhost:{self.chrome_debugging_port}")
                
                # Use the first existing context or create a new one (usually default context exists)
                if self.browser.contexts:
                    self.context = self.browser.contexts[0]
                else:
                    self.context = await self.browser.new_context()
                print(f"   ✓ Connected to existing Chrome session")
            except Exception as e:
                print(f"   ⚠️  Could not connect to existing Chrome: {e}")
                print("   Make sure Chrome is running with: --remote-debugging-port=9222")
                print("   Falling back to launching new browser...")
                self.use_existing_chrome = False
        
        if not self.use_existing_chrome:
            # Fallback to standard launch
            self.playwright = await async_playwright().start()
            
            # Launch browser with anti-detection args (Cloudflare bypass)
            launch_args = []
            if self.stealth_mode:
                launch_args = [
                    "--disable-blink-features=AutomationControlled",
                    "--disable-dev-shm-usage",
                    "--no-sandbox",
                    "--disable-setuid-sandbox",
                    "--disable-web-security",
                    "--disable-features=IsolateOrigins,site-per-process",
                    "--disable-infobars",
                    "--disable-notifications"
                ]
            else:
                # Minimal args for non-stealth mode
                launch_args = ["--disable-dev-shm-usage"]
            
            self.browser = await self.playwright.chromium.launch(
                headless=self.headless,
                slow_mo=self.slow_mo,
                args=launch_args
            )
            
            # Create context with proxy and realistic settings
            context_options = {
                "viewport": {"width": 1920, "height": 1080},
                "user_agent": self.user_agent,
                "locale": "en-US",
                "timezone_id": "America/New_York"
            }
            
            if proxy_config:
                context_options["proxy"] = proxy_config
            
            self.context = await self.browser.new_context(**context_options)
            
            # Add stealth scripts to avoid detection (if enabled)
            if self.stealth_mode:
                await self.context.add_init_script("""
                    Object.defineProperty(navigator, 'webdriver', {
                        get: () => undefined
                    });
                    Object.defineProperty(navigator, 'plugins', {
                        get: () => [1, 2, 3, 4, 5]
                    });
                    window.chrome = { runtime: {} };
                    Object.defineProperty(navigator, 'languages', {
                        get: () => ['en-US', 'en']
                    });
                """)
        
        # Open a new page in the context
        if self.use_existing_chrome:
             # Try to reuse existing blank page if available to avoid clutter
             pages = self.context.pages
             if pages and (pages[-1].url == "about:blank" or pages[-1].url == "chrome://newtab/"):
                 self.page = pages[-1]
             else:
                 self.page = await self.context.new_page()
        else:
            self.page = await self.context.new_page()
    
    async def load_session_for_site(self, site: str, identifier: str = "default") -> bool:
        """
        Load saved cookies for a site
        
        Args:
            site: Site name (e.g., 'linkedin', 'naukri')
            identifier: Unique identifier (email/username or 'default')
        
        Returns:
            True if cookies were loaded, False otherwise
        """
        if not self.page:
            return False
        
        return await self.session_manager.load_cookies(self.page, site, identifier)
    
    async def save_session_for_site(self, site: str, identifier: str = "default") -> bool:
        """
        Save cookies for a site
        
        Args:
            site: Site name
            identifier: Unique identifier
        
        Returns:
            True if cookies were saved, False otherwise
        """
        if not self.page:
            return False
        
        return self.session_manager.save_cookies(self.page, site, identifier)
    
    async def is_session_valid_for_site(self, site: str) -> bool:
        """
        Check if session is valid for a site
        
        Args:
            site: Site name
        
        Returns:
            True if session is valid, False otherwise
        """
        if not self.page:
            return False
        
        return await self.session_manager.is_session_valid(self.page, site)
    
    async def stop(self):
        """Stop browser and cleanup (deterministic order with null safety)"""
        try:
            if self.page is not None:
                await self.page.close()
                self.page = None
        except Exception as e:
            print(f"Cleanup warning (page): {e}")
        
        try:
            if self.context is not None:
                await self.context.close()
                self.context = None
        except Exception as e:
            print(f"Cleanup warning (context): {e}")
        
        try:
            if self.browser is not None:
                await self.browser.close()
                self.browser = None
        except Exception as e:
            print(f"Cleanup warning (browser): {e}")
        
        try:
            if self.playwright is not None:
                await self.playwright.stop()
        except Exception as e:
            print(f"Cleanup warning (playwright): {e}")
        finally:
            # Ensure playwright is None even if stop() fails
            self.playwright = None
        
        # Disconnect VPN if configured
        try:
            if self.vpn_manager:
                self.vpn_manager.disconnect()
        except:
            pass
    
    async def navigate(self, url: str, max_retries: int = 3) -> bool:
        """
        Navigate to URL with retry logic and access denial detection
        
        Args:
            url: URL to navigate to
            max_retries: Maximum number of retry attempts
            
        Returns:
            True if successful, False otherwise (False if blocked/denied)
        """
        if not self.page:
            raise RuntimeError("Browser not started. Call start() first.")
        
        for attempt in range(max_retries):
            try:
                await self.page.goto(url, wait_until="domcontentloaded", timeout=self.timeout)
                # Wait for network idle with configurable timeout
                try:
                    await self.page.wait_for_load_state("networkidle", timeout=self.network_idle_timeout)
                except:
                    # If networkidle times out, wait a bit more for dynamic content
                    await asyncio.sleep(2)
                
                # Randomized mouse movement (Stealth)
                if self.stealth_mode:
                    await self._mouse_jitter()
                
                await self._human_delay()
                
                # Check if page is blocked/denied after navigation
                if await self.should_skip_page():
                    print(f"      ⚠️  Page blocked/denied after navigation: {url[:60]}")
                    return False  # Return False to indicate page is not accessible
                
                return True
            except Exception as e:
                error_str = str(e).lower()
                # Check if error indicates blocking
                if any(indicator in error_str for indicator in ["403", "forbidden", "access denied", "blocked"]):
                    print(f"      ⚠️  Access denied/blocked: {url[:60]}")
                    return False
                
                if attempt < max_retries - 1:
                    wait_time = 5 * (2 ** attempt)  # Exponential backoff
                    await asyncio.sleep(wait_time)
                    continue
                else:
                    # Don't raise, just return False for better error handling
                    print(f"      ⚠️  Navigation failed: {str(e)[:50]}")
                    return False
        return False
    
    async def _human_delay(self, min_seconds: float = 1.0, max_seconds: float = 4.0):
        """Add human-like random delay"""
        delay = random.uniform(min_seconds, max_seconds)
        await asyncio.sleep(delay)

    async def _mouse_jitter(self):
        """Simulate human-like mouse movement"""
        if not self.page:
            return
        
        try:
            # Get viewport size
            viewport = self.page.viewport_size
            if not viewport:
                viewport = {"width": 1920, "height": 1080}
            
            width = viewport["width"]
            height = viewport["height"]
            
            # Random movements
            for _ in range(random.randint(2, 5)):
                x = random.randint(0, width)
                y = random.randint(0, height)
                await self.page.mouse.move(x, y, steps=random.randint(5, 10))
                await asyncio.sleep(random.uniform(0.1, 0.3))
        except:
            pass
    
    async def search_duckduckgo(self, query: str, max_results: int = 10) -> List[str]:
        """
        Search DuckDuckGo and return result URLs
        
        Args:
            query: Search query
            max_results: Maximum number of results to return
            
        Returns:
            List of URLs from search results
        """
        if not self.page:
            raise RuntimeError("Browser not started. Call start() first.")
        
        try:
            search_url = f"https://duckduckgo.com/?q={query.replace(' ', '+')}"
            await self.navigate(search_url)
            
            # Wait for results
            await asyncio.sleep(2)
            
            # Try multiple selectors for robustness
            urls = []
            selectors = [
                ".result__a",
                "a[data-testid='result-title-a']",
                "a.result__url",
                ".result-link"
            ]
            
            for selector in selectors:
                try:
                    links = await self.page.locator(selector).all()
                    for link in links[:max_results]:
                        try:
                            href = await link.get_attribute("href")
                            if href and href.startswith("http"):
                                urls.append(href)
                        except:
                            continue
                    if urls:
                        break
                except:
                    continue
            
            # Filter out bad URLs
            urls = self._filter_bad_urls(urls)
            
            return urls[:max_results]
        
        except Exception as e:
            print(f"Error in DuckDuckGo search: {e}")
            return []
    
    def _filter_bad_urls(self, urls: List[str]) -> List[str]:
        """Filter out irrelevant URLs"""
        bad_domains = [
            "apps.apple.com",
            "play.google.com",
            "facebook.com",
            "twitter.com",
            "instagram.com"
        ]
        
        filtered = []
        for url in urls:
            domain = urlparse(url).netloc.lower()
            if not any(bad in domain for bad in bad_domains):
                filtered.append(url)
        
        return filtered
    
    async def get_page_content(self, url: str = None) -> str:
        """
        Get text content from current page or specified URL
        
        Args:
            url: URL to navigate to (optional, uses current page if not provided)
            
        Returns:
            Page text content
        """
        if not self.page:
            raise RuntimeError("Browser not started. Call start() first.")
        
        try:
            if url:
                await self.navigate(url)
            
            # Wait for content to load
            await self.page.wait_for_load_state("domcontentloaded", timeout=30000)
            await asyncio.sleep(1)
            
            # Scroll to load dynamic content
            await self.page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
            await asyncio.sleep(1)
            
            # Get content
            content = await self.page.locator("body").inner_text()
            return content or ""
        
        except Exception as e:
            print(f"Error getting page content: {e}")
            return ""
    
    async def should_skip_page(self) -> bool:
        """Check if page should be skipped (login/CAPTCHA/Access Denied)"""
        if not self.page:
            return False
        
        try:
            # Get page text for content-based checks
            page_text = ""
            try:
                page_text = await self.page.locator("body").inner_text()
                page_text_lower = page_text.lower()
            except:
                page_text_lower = ""
            
            # Check for Access Denied / Blocked pages
            access_denied_indicators = [
                "access denied",
                "you don't have permission",
                "access to this page has been denied",
                "blocked",
                "forbidden",
                "403 forbidden",
                "cloudflare",
                "checking your browser",
                "please wait...",
                "ddos protection",
                "errors.edgesuite.net",  # Akamai error pages
                "reference #",  # Error reference numbers
                "this request has been blocked",
                "your request has been blocked"
            ]
            
            for indicator in access_denied_indicators:
                if indicator in page_text_lower:
                    return True
            
            # Check page title for blocking indicators
            try:
                page_title = await self.page.title()
                title_lower = page_title.lower()
                if any(indicator in title_lower for indicator in ["access denied", "blocked", "forbidden", "403"]):
                    return True
            except:
                pass
            
            # Check URL for error indicators
            try:
                current_url = self.page.url.lower()
                if any(indicator in current_url for indicator in ["error", "blocked", "denied", "403", "forbidden"]):
                    return True
            except:
                pass
            
            # Check for login page indicators
            login_selectors = [
                'button:has-text("Sign in")',
                'button:has-text("Login")',
                'input[type="email"]',
                'a[href*="login"]'
            ]
            
            for selector in login_selectors:
                try:
                    element = self.page.locator(selector).first
                    if await element.count() > 0:
                        return True
                except:
                    continue
            
            # Check for CAPTCHA
            if "captcha" in page_text_lower or "verify you're human" in page_text_lower:
                return True
            
            return False
        
        except:
            return False
    
    async def apply_to_job(self, job_url: str, application_content: Dict[str, Any], resume_path: str) -> Dict[str, Any]:
        """
        Apply to a job using browser automation (with better error handling)
        
        Args:
            job_url: URL of the job posting
            application_content: Generated application content
            resume_path: Path to resume file
            
        Returns:
            Application result dictionary
        """
        if not self.page:
            raise RuntimeError("Browser not started. Call start() first.")
        
        try:
            await self.navigate(job_url)
            
            # Check if should skip
            if await self.should_skip_page():
                return {
                    "status": "skipped",
                    "reason": "Login/CAPTCHA required",
                    "timestamp": ""
                }
            
            # Wait for page to be fully loaded
            try:
                await self.page.wait_for_load_state("domcontentloaded", timeout=30000)
                await asyncio.sleep(1)  # Additional wait for dynamic content
            except:
                pass
            
            # Try to find and fill form
            form_answers = application_content.get("form_answers", {})
            
            # Find text inputs and fill them (with visibility checks)
            inputs = await self.page.locator("input[type='text'], input[type='email'], input[type='tel'], textarea").all()
            filled_count = 0
            
            for input_elem in inputs[:15]:  # Limit to first 15 inputs
                try:
                    # Check if element is visible and enabled
                    if not await input_elem.is_visible(timeout=2000):
                        continue
                    if not await input_elem.is_enabled(timeout=1000):
                        continue
                    
                    await input_elem.scroll_into_view_if_needed()
                    await asyncio.sleep(0.3)
                    
                    # Try to get label or placeholder to determine what to fill
                    label = await input_elem.get_attribute("placeholder") or await input_elem.get_attribute("name") or await input_elem.get_attribute("id") or ""
                    label_lower = label.lower()
                    
                    # Fill based on label
                    if "name" in label_lower or "full name" in label_lower:
                        await input_elem.fill(form_answers.get("full_name", ""))
                        filled_count += 1
                    elif "email" in label_lower:
                        await input_elem.fill(form_answers.get("email", ""))
                        filled_count += 1
                    elif "phone" in label_lower or "mobile" in label_lower:
                        await input_elem.fill(form_answers.get("phone", ""))
                        filled_count += 1
                    
                    await self._human_delay(0.3, 0.7)
                except Exception as e:
                    # Skip this input if there's an error
                    continue
            
            # Upload resume if file input found
            try:
                file_input = self.page.locator("input[type='file']").first
                if await file_input.count() > 0 and await file_input.is_visible(timeout=2000):
                    await file_input.set_input_files(resume_path)
                    await self._human_delay(1, 2)
            except:
                pass
            
            # Find and click submit button (with better selectors)
            submit_selectors = [
                'button[type="submit"]',
                'button:has-text("Submit")',
                'button:has-text("Apply")',
                'button:has-text("Apply Now")',
                'button:has-text("Send Application")',
                'input[type="submit"]',
                'button[class*="submit"]',
                'button[class*="apply"]'
            ]
            
            for selector in submit_selectors:
                try:
                    button = self.page.locator(selector).first
                    if await button.count() > 0:
                        # Check if button is visible and enabled
                        if not await button.is_visible(timeout=2000):
                            continue
                        if not await button.is_enabled(timeout=1000):
                            continue
                        
                        await button.scroll_into_view_if_needed()
                        await asyncio.sleep(0.5)
                        await button.click(timeout=10000)
                        await self._human_delay(2, 3)
                        
                        # Check if submission was successful
                        try:
                            await asyncio.sleep(2)  # Wait for page to update
                            page_text = await self.page.locator("body").inner_text()
                            if any(phrase in page_text.lower() for phrase in ["thank you", "submitted", "application received", "success"]):
                                return {
                                    "status": "submitted",
                                    "reason": "Application submitted successfully",
                                    "timestamp": ""
                                }
                        except:
                            pass
                        
                        # If we clicked submit, assume success (even if we can't verify)
                        return {
                            "status": "submitted",
                            "reason": "Submit button clicked",
                            "timestamp": ""
                        }
                except Exception as e:
                    # Try next selector
                    continue
            
            return {
                "status": "skipped",
                "reason": f"Could not find submit button (filled {filled_count} fields)",
                "timestamp": ""
            }
        
        except Exception as e:
            return {
                "status": "failed",
                "reason": f"Error: {str(e)[:100]}",
                "timestamp": ""
            }

