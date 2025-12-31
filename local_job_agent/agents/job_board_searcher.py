"""
Job Board Searcher - Handles LinkedIn and Naukri job discovery
Based on patterns from Auto_job_applier_linkedIn and EasyApplyJobsBot
"""
from typing import List, Dict, Any
from urllib.parse import quote


class JobBoardSearcher:
    """
    Generates search URLs for LinkedIn and Naukri job boards
    """
    
    def __init__(self):
        pass
    
    def generate_linkedin_urls(self, job_titles: List[str], locations: List[str], 
                              date_posted: str = "Past week", 
                              experience_level: List[str] = None,
                              job_type: List[str] = None,
                              remote: bool = False) -> List[str]:
        """
        Generate LinkedIn job search URLs
        
        Args:
            job_titles: List of job titles to search
            locations: List of locations to search
            date_posted: "Any time", "Past month", "Past week", "Past 24 hours"
            experience_level: ["Internship", "Entry level", "Associate", "Mid-Senior level", "Director", "Executive"]
            job_type: ["Full-time", "Part-time", "Contract", "Temporary", "Volunteer", "Internship", "Other"]
            remote: True for remote jobs only
        
        Returns:
            List of LinkedIn search URLs
        """
        urls = []
        base_url = "https://www.linkedin.com/jobs/search/"
        
        for job_title in job_titles:
            for location in locations:
                # Build query parameters
                params = {
                    "keywords": job_title,
                    "location": location,
                    "f_TPR": self._get_date_filter(date_posted),
                    "f_E": self._get_experience_filter(experience_level) if experience_level else "",
                    "f_JT": self._get_job_type_filter(job_type) if job_type else "",
                    "f_WT": "2" if remote else "",  # 2 = Remote
                    "f_AL": "true",  # Easy Apply
                    "position": "1",
                    "pageNum": "0"
                }
                
                # Build URL
                query_parts = []
                if params["keywords"]:
                    query_parts.append(f"keywords={quote(params['keywords'])}")
                if params["location"]:
                    query_parts.append(f"location={quote(params['location'])}")
                if params["f_TPR"]:
                    query_parts.append(f"f_TPR={params['f_TPR']}")
                if params["f_E"]:
                    query_parts.append(f"f_E={params['f_E']}")
                if params["f_JT"]:
                    query_parts.append(f"f_JT={params['f_JT']}")
                if params["f_WT"]:
                    query_parts.append(f"f_WT={params['f_WT']}")
                if params["f_AL"]:
                    query_parts.append(f"f_AL={params['f_AL']}")
                
                url = base_url + "?" + "&".join(query_parts)
                urls.append(url)
        
        return urls
    
    def generate_naukri_urls(self, job_titles: List[str], locations: List[str],
                            experience: str = "0-5",  # Format: "0-5", "5-10", etc.
                            salary: str = "") -> List[str]:
        """
        Generate Naukri job search URLs
        
        Args:
            job_titles: List of job titles to search
            locations: List of locations to search
            experience: Experience range (e.g., "0-5", "5-10")
            salary: Salary range (optional)
        
        Returns:
            List of Naukri search URLs
        """
        urls = []
        base_url = "https://www.naukri.com/jobapi/v3/search"
        
        for job_title in job_titles:
            for location in locations:
                # Naukri uses API-style URLs
                params = {
                    "noOfResults": "20",
                    "urlType": "search_by_keyword",
                    "searchType": "adv",
                    "keyword": job_title,
                    "location": location,
                    "experience": experience,
                    "salary": salary,
                    "pageNo": "0"
                }
                
                query_parts = []
                for key, value in params.items():
                    if value:
                        query_parts.append(f"{key}={quote(str(value))}")
                
                url = base_url + "?" + "&".join(query_parts)
                urls.append(url)
        
        # Also try direct search URLs
        direct_urls = []
        for job_title in job_titles:
            for location in locations:
                url = f"https://www.naukri.com/{job_title.replace(' ', '-')}-jobs-in-{location.replace(' ', '-')}"
                direct_urls.append(url)
        
        return urls + direct_urls
    
    def _get_date_filter(self, date_posted: str) -> str:
        """Convert date_posted to LinkedIn filter value"""
        mapping = {
            "Past 24 hours": "r86400",
            "Past week": "r604800",
            "Past month": "r2592000",
            "Any time": ""
        }
        return mapping.get(date_posted, "")
    
    def _get_experience_filter(self, experience_level: List[str]) -> str:
        """Convert experience level to LinkedIn filter value"""
        mapping = {
            "Internship": "1",
            "Entry level": "2",
            "Associate": "3",
            "Mid-Senior level": "4",
            "Director": "5",
            "Executive": "6"
        }
        values = [mapping.get(level, "") for level in experience_level if level in mapping]
        return ",".join(values) if values else ""
    
    def _get_job_type_filter(self, job_type: List[str]) -> str:
        """Convert job type to LinkedIn filter value"""
        mapping = {
            "Full-time": "F",
            "Part-time": "P",
            "Contract": "C",
            "Temporary": "T",
            "Volunteer": "V",
            "Internship": "I",
            "Other": "O"
        }
        values = [mapping.get(jt, "") for jt in job_type if jt in mapping]
        return ",".join(values) if values else ""

    def generate_indeed_urls(self, job_titles: List[str], locations: List[str]) -> List[str]:
        """
        Generate Indeed job search URLs (India focused if location implies, otherwise global)
        
        Args:
            job_titles: List of job titles to search
            locations: List of locations to search
            
        Returns:
            List of Indeed search URLs
        """
        urls = []
        
        for job_title in job_titles:
            for location in locations:
                # Basic domain logic
                domain = "www.indeed.com"
                if any(loc.lower() in ["india", "bangalore", "delhi", "mumbai", "hyderabad", "chennai", "pune", "gurgaon", "noida"] for loc in [location]):
                    domain = "in.indeed.com"
                
                # Build URL: https://in.indeed.com/jobs?q=Frontend+Developer&l=Bangalore
                q = quote(job_title)
                l = quote(location)
                url = f"https://{domain}/jobs?q={q}&l={l}&sort=date"  # sort=date for freshness
                urls.append(url)
                
        return urls

