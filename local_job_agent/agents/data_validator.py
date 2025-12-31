"""
Data Validator - Validates and fixes job data before storing
"""
import re
from typing import Dict, Any, Optional
from urllib.parse import urlparse, urljoin

class DataValidator:
    """
    Validates and fixes job data to ensure quality
    """
    
    # Common domain to company name mappings
    DOMAIN_COMPANY_MAP = {
        'aws.amazon.com': 'Amazon Web Services',
        'amazon.com': 'Amazon',
        'microsoft.com': 'Microsoft',
        'google.com': 'Google',
        'oracle.com': 'Oracle',
        'intuit.com': 'Intuit',
        'phonepe.com': 'PhonePe',
        'zoho.com': 'Zoho',
        'infosys.com': 'Infosys',
        'tcs.com': 'Tata Consultancy Services',
        'wipro.com': 'Wipro',
        'accenture.com': 'Accenture',
        'cognizant.com': 'Cognizant',
        'hcl.com': 'HCL Technologies',
        'techmahindra.com': 'Tech Mahindra',
        'ibm.com': 'IBM',
        'sap.com': 'SAP',
        'salesforce.com': 'Salesforce',
        'adobe.com': 'Adobe',
        'vmware.com': 'VMware',
        'cisco.com': 'Cisco',
        'qualcomm.com': 'Qualcomm',
        'sony.com': 'Sony',
        'samsung.com': 'Samsung',
        'apple.com': 'Apple',
        'meta.com': 'Meta',
        'facebook.com': 'Meta',
        'netflix.com': 'Netflix',
        'uber.com': 'Uber',
        'airbnb.com': 'Airbnb',
        'linkedin.com': 'LinkedIn',
        'twitter.com': 'Twitter',
        'x.com': 'X (Twitter)',
        'nvidia.com': 'NVIDIA',
        'intel.com': 'Intel',
        'amd.com': 'AMD',
        'nvidia.com': 'NVIDIA'
    }
    
    def __init__(self):
        pass
    
    def validate_and_fix_job(self, job: Dict[str, Any], source_url: str = "") -> Dict[str, Any]:
        """
        Validate and fix job data
        
        Args:
            job: Job dictionary to validate
            source_url: Source URL where job was found (for company extraction)
        
        Returns:
            Fixed job dictionary
        """
        fixed_job = job.copy()
        
        # Fix 1: Extract company name if missing
        company = fixed_job.get("company", "").strip()
        if not company:
            company = self._extract_company_from_url(fixed_job.get("url", ""), source_url)
            fixed_job["company"] = company
        
        # Fix 2: Validate and fix URL
        url = fixed_job.get("url", "").strip()
        if url:
            fixed_url = self._validate_and_fix_url(url, source_url)
            
            # If URL was actually a company name, move it
            if fixed_url == url and not self._is_valid_url(url):
                if not company or company == "":
                    fixed_job["company"] = url
                    fixed_job["url"] = source_url  # Use source URL as fallback
                else:
                    fixed_job["url"] = source_url
            else:
                fixed_job["url"] = fixed_url
        else:
            fixed_job["url"] = source_url if source_url else ""
        
        # Fix 3: Fix location in company field
        if company and self._is_location_in_company_field(company):
            # Move company to location if location is empty
            if not fixed_job.get("location", "").strip():
                fixed_job["location"] = company
            fixed_job["company"] = self._extract_company_from_url(
                fixed_job.get("url", ""), source_url
            )
        
        # Fix 4: Ensure required fields exist
        if not fixed_job.get("title", "").strip():
            fixed_job["title"] = job.get("job_title", "") or ""
        
        if not fixed_job.get("location", "").strip():
            fixed_job["location"] = ""
        
        if not fixed_job.get("description", "").strip():
            fixed_job["description"] = ""
        
        return fixed_job
    
    def _extract_company_from_url(self, job_url: str, source_url: str = "") -> str:
        """
        Extract company name from URL
        
        Args:
            job_url: Job URL
            source_url: Source/career page URL
        
        Returns:
            Company name or empty string
        """
        # Try job_url first
        for url in [job_url, source_url]:
            if not url or not self._is_valid_url(url):
                continue
            
            try:
                parsed = urlparse(url)
                domain = parsed.netloc.lower()
                
                # Remove www. prefix
                if domain.startswith('www.'):
                    domain = domain[4:]
                
                # Check domain mapping
                if domain in self.DOMAIN_COMPANY_MAP:
                    return self.DOMAIN_COMPANY_MAP[domain]
                
                # Extract from subdomain (e.g., careers.company.com -> company)
                parts = domain.split('.')
                if len(parts) >= 2:
                    # Skip common prefixes
                    prefixes = ['careers', 'jobs', 'job', 'www', 'career', 'recruiting', 'recruitment']
                    main_domain = parts[0] if parts[0] not in prefixes else (parts[1] if len(parts) > 1 else parts[0])
                    
                    # Capitalize first letter
                    if main_domain:
                        return main_domain.capitalize()
            
            except Exception:
                continue
        
        return ""
    
    def _validate_and_fix_url(self, url: str, source_url: str = "") -> str:
        """
        Validate URL and fix if invalid
        
        Args:
            url: URL to validate
            source_url: Source URL for constructing absolute URLs
        
        Returns:
            Valid URL or source_url as fallback
        """
        # If already valid URL, return as is
        if self._is_valid_url(url):
            return url
        
        # If relative URL, make absolute
        if url.startswith('/'):
            if source_url:
                try:
                    return urljoin(source_url, url)
                except:
                    pass
            return source_url if source_url else ""
        
        # If it's not a URL at all (company name, etc.), return source_url
        return source_url if source_url else ""
    
    def _is_valid_url(self, url: str) -> bool:
        """
        Check if string is a valid URL
        
        Args:
            url: String to check
        
        Returns:
            True if valid URL
        """
        if not url or not isinstance(url, str):
            return False
        
        url = url.strip()
        
        # Must start with http:// or https://
        if not (url.startswith('http://') or url.startswith('https://')):
            return False
        
        # Basic URL structure check
        try:
            parsed = urlparse(url)
            return bool(parsed.netloc)
        except:
            return False
    
    def _is_location_in_company_field(self, company: str) -> bool:
        """
        Check if company field contains location data
        
        Args:
            company: Company field value
        
        Returns:
            True if looks like location
        """
        if not company:
            return False
        
        company_lower = company.lower()
        
        # Check for location indicators
        location_indicators = [
            'india', 'bangalore', 'hyderabad', 'chennai', 'mumbai', 'delhi',
            'pune', 'kolkata', 'gurgaon', 'noida', 'madhya', 'pradesh',
            'karnataka', 'tamil nadu', 'maharashtra', 'telangana', 'andhra',
            'state', 'province', 'region', 'city', 'remote', 'onsite'
        ]
        
        # If contains location indicators and no common company words
        has_location = any(indicator in company_lower for indicator in location_indicators)
        has_company = any(word in company_lower for word in ['ltd', 'limited', 'inc', 'corp', 'technologies', 'systems', 'solutions', 'services'])
        
        return has_location and not has_company

