"""
Page Validator - Heuristics to detect traps, login walls, and non-job pages
"""
import logging
from typing import Dict, Any, Tuple

logger = logging.getLogger(__name__)

class PageValidator:
    """
    Validates pages using fast heuristics before expensive LLM processing.
    Detects: Login walls, Auth traps, Cloudflare, Irrelevant content.
    """
    
    # URL patterns that act as immediate stop signals
    BLOCK_PATTERNS = [
        "/login", "/signin", "/auth", "/join", "/register",
        "/forgot-password", "/reset-password",
        "linkedin.com/feed", "linkedin.com/messaging",
        "myworkdayjobs.com/en-US/login",
        "accounts.google.com"
    ]
    
    # Title patterns indicating a blocked/irrelevant page
    BLOCK_TITLES = [
        "login", "sign in", "register", "auth", "security check",
        "access denied", "403 forbidden", "page not found"
    ]

    def __init__(self):
        pass
        
    async def validate_page(self, page) -> Tuple[bool, str]:
        """
        Check if page is valid for job extraction.
        
        Args:
            page: Playwright page object
            
        Returns:
            (is_valid, reason)
        """
        try:
            url = page.url.lower()
            title = await page.title()
            title_lower = title.lower()
            
            # 1. Check URL patterns
            for pattern in self.BLOCK_PATTERNS:
                if pattern in url:
                    return False, f"Blocked URL pattern: {pattern}"
            
            # 2. Check Title patterns
            for pattern in self.BLOCK_TITLES:
                if pattern in title_lower:
                    return False, f"Blocked Title pattern: {pattern}"
            
            # 3. Check Content (Quick Scan)
            # Heuristic: Login forms often have specific buttons and few links
            try:
                # Check for prominent login buttons if on a suspicious path
                if "apply" in url or "job" in url:
                    # Allow "Apply" pages but check if it's JUST a login form
                    # This is harder to do safely without false positives, so we keep it simple for now
                    pass
                else:
                    # If it's a generic page
                    login_buttons = page.locator("button:has-text('Sign in'), button:has-text('Log in')")
                    if await login_buttons.count() > 0 and await page.locator("a").count() < 10:
                        return False, "Suspected Login Wall (Low link count + Login button)"
                        
            except Exception:
                pass # Ignore detection errors, default to safe
                
            return True, "Valid"
            
        except Exception as e:
            logger.warning(f"Validation error: {e}")
            return True, "Validation Failed (Safe Fallback)"
