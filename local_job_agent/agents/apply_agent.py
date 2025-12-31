"""
Apply Agent - Handles job application automation
"""
from typing import Dict, Any
from agent.ollama_client import OllamaClient
from agent.application_generator import ApplicationGenerator
from agent.browser_agent_async import BrowserAgentAsync
import asyncio
from agent.job_deduplicator import JobDeduplicator


class ApplyAgent:
    """
    Autonomous apply agent that handles job applications
    
    Responsibilities:
    - Generate application content
    - Fill application forms
    - Handle ATS systems
    - Submit applications
    """
    
    def __init__(self, config: Dict[str, Any], ollama_client: OllamaClient, model: str):
        """
        Initialize apply agent
        
        Args:
            config: Configuration dictionary
            ollama_client: Ollama client instance
            model: Model to use for application generation
        """
        self.config = config
        self.ollama_client = ollama_client
        self.resume_data = config.get("resume_data", {})
        self.personal_info = config.get("personal_info", {})
        
        self.application_generator = ApplicationGenerator(
            ollama_client,
            self.resume_data,
            self.personal_info,
            model
        )
        
        browser_config = config.get("browser", {})
        self.browser_agent = BrowserAgentAsync(
            headless=browser_config.get("headless", False),
            slow_mo=browser_config.get("slow_mo", 100),
            timeout=browser_config.get("timeout", 90000),
            network_idle_timeout=browser_config.get("network_idle_timeout", 45000),
            stealth_mode=browser_config.get("stealth_mode", True),
            user_agent=browser_config.get("user_agent"),
            vpn_config=config.get("vpn", {})
        )
        
        self.job_deduplicator = JobDeduplicator()
        
        # Browser will be started async when needed
        self._browser_started = False
    
    async def apply_to_job(self, job: Dict[str, Any]) -> Dict[str, Any]:
        """
        Apply to a job
        
        Args:
            job: Job dictionary with job information
            
        Returns:
            Application result dictionary
        """
        # Check for duplicates
        job_hash = self.job_deduplicator.hash_job(job)
        if self.job_deduplicator.is_duplicate(job_hash):
            return {
                "status": "skipped",
                "reason": "Duplicate job",
                "timestamp": ""
            }
        
        # Mark as seen
        self.job_deduplicator.mark_seen(job_hash)
        
        try:
            # Start browser if not already started
            if not self._browser_started:
                await self.browser_agent.start()
                self._browser_started = True
            
            # Generate application content
            application_content = self.application_generator.generate_application_content(job)
            
            # Apply using browser agent
            resume_path = self.config.get("resume_path", "")
            result = await self.browser_agent.apply_to_job(
                job.get("url", ""),
                application_content,
                resume_path
            )
            
            return result
        
        except Exception as e:
            return {
                "status": "failed",
                "reason": f"Error: {str(e)[:100]}",
                "timestamp": ""
            }
    
    async def cleanup(self):
        """Cleanup browser resources"""
        if self.browser_agent and self._browser_started:
            await self.browser_agent.stop()

