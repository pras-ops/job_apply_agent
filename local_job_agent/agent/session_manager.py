"""
Session Manager - Handles cookie and session management for websites
"""
import os
import pickle
import hashlib
from typing import Optional, Dict, Any
from pathlib import Path

class SessionManager:
    """
    Manages browser sessions by saving and loading cookies
    """
    
    def __init__(self, cookies_dir: str = "./logs/cookies"):
        """
        Initialize session manager
        
        Args:
            cookies_dir: Directory to store cookie files
        """
        self.cookies_dir = Path(cookies_dir)
        self.cookies_dir.mkdir(parents=True, exist_ok=True)
    
    def _get_cookie_path(self, site: str, identifier: str = "default") -> Path:
        """
        Get cookie file path for a site
        
        Args:
            site: Site name (e.g., 'linkedin', 'naukri')
            identifier: Unique identifier (email/username hash or 'default')
        
        Returns:
            Path to cookie file
        """
        # Create hash of identifier for filename
        if identifier != "default":
            identifier_hash = hashlib.md5(identifier.encode('utf-8')).hexdigest()[:8]
            filename = f"{site}_{identifier_hash}.pkl"
        else:
            filename = f"{site}_default.pkl"
        
        return self.cookies_dir / filename
    
    def save_cookies(self, page, site: str, identifier: str = "default") -> bool:
        """
        Save cookies from browser page
        
        Args:
            page: Playwright page object
            site: Site name (e.g., 'linkedin', 'naukri')
            identifier: Unique identifier (email/username or 'default')
        
        Returns:
            True if successful, False otherwise
        """
        try:
            cookies = page.context.cookies()
            cookie_path = self._get_cookie_path(site, identifier)
            
            with open(cookie_path, 'wb') as f:
                pickle.dump(cookies, f)
            
            print(f"      ✓ Saved cookies for {site} ({len(cookies)} cookies)")
            return True
        except Exception as e:
            print(f"      ⚠️  Failed to save cookies for {site}: {e}")
            return False
    
    async def load_cookies(self, page, site: str, identifier: str = "default") -> bool:
        """
        Load cookies into browser page
        
        Args:
            page: Playwright page object
            site: Site name (e.g., 'linkedin', 'naukri')
            identifier: Unique identifier (email/username or 'default')
        
        Returns:
            True if cookies were loaded, False otherwise
        """
        try:
            cookie_path = self._get_cookie_path(site, identifier)
            
            if not cookie_path.exists():
                return False
            
            with open(cookie_path, 'rb') as f:
                cookies = pickle.load(f)
            
            if cookies:
                # Navigate to domain first to set cookies
                if site == "linkedin":
                    await_url = "https://www.linkedin.com"
                elif site == "naukri":
                    await_url = "https://www.naukri.com"
                else:
                    await_url = f"https://www.{site}.com"
                
                try:
                    await page.goto(await_url, wait_until="domcontentloaded", timeout=10000)
                except:
                    pass
                
                # Add cookies to context
                await page.context.add_cookies(cookies)
                print(f"      ✓ Loaded cookies for {site} ({len(cookies)} cookies)")
                return True
            
            return False
        except Exception as e:
            print(f"      ⚠️  Failed to load cookies for {site}: {e}")
            return False
    
    def has_cookies(self, site: str, identifier: str = "default") -> bool:
        """
        Check if cookies exist for a site
        
        Args:
            site: Site name
            identifier: Unique identifier
        
        Returns:
            True if cookie file exists, False otherwise
        """
        cookie_path = self._get_cookie_path(site, identifier)
        return cookie_path.exists()
    
    def delete_cookies(self, site: str, identifier: str = "default") -> bool:
        """
        Delete saved cookies for a site
        
        Args:
            site: Site name
            identifier: Unique identifier
        
        Returns:
            True if deleted, False otherwise
        """
        try:
            cookie_path = self._get_cookie_path(site, identifier)
            if cookie_path.exists():
                cookie_path.unlink()
                print(f"      ✓ Deleted cookies for {site}")
                return True
            return False
        except Exception as e:
            print(f"      ⚠️  Failed to delete cookies for {site}: {e}")
            return False
    
    async def is_session_valid(self, page, site: str) -> bool:
        """
        Check if session is still valid by checking if user is logged in
        
        Args:
            page: Playwright page object
            site: Site name
        
        Returns:
            True if session is valid, False otherwise
        """
        try:
            if site == "linkedin":
                await page.goto("https://www.linkedin.com/feed", wait_until="domcontentloaded", timeout=15000)
                # Check for feed or profile indicator (not login page)
                url = page.url
                if "feed" in url or "in/" in url:
                    return True
                return False
            elif site == "naukri":
                await page.goto("https://www.naukri.com/mnjuser/homepage", wait_until="domcontentloaded", timeout=15000)
                url = page.url
                if "homepage" in url or "dashboard" in url:
                    return True
                return False
            else:
                # Generic check - if we're not on login page, assume logged in
                await page.goto(f"https://www.{site}.com", wait_until="domcontentloaded", timeout=15000)
                url = page.url
                if "login" not in url.lower():
                    return True
                return False
        except Exception as e:
            print(f"      ⚠️  Error checking session validity: {e}")
            return False

