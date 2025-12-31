"""
Resume Generator - Generates tailored resumes based on job descriptions
"""
from typing import Dict, Any, Optional
from agent.ollama_client import OllamaClient

class ResumeGenerator:
    """
    Generates and tailors resumes for specific job applications
    """
    
    def __init__(self, ollama_client: OllamaClient, model: str = "llama3.1:8b"):
        """
        Initialize resume generator
        
        Args:
            ollama_client: Ollama client instance
            model: Model to use for resume generation
        """
        self.ollama_client = ollama_client
        self.model = model
    
    def tailor_resume(self, base_resume: str, job_description: str, job_requirements: str = "") -> str:
        """
        Tailor resume content for a specific job
        
        Args:
            base_resume: Original resume text
            job_description: Job description
            job_requirements: Job requirements (optional)
        
        Returns:
            Tailored resume text
        """
        system_prompt = """You are a professional resume tailor. Your task is to modify a resume to better match a job description while maintaining truthfulness.

Guidelines:
- Emphasize relevant skills and experiences
- Use keywords from the job description
- Maintain the original structure and format
- Do not fabricate experience or skills
- Focus on achievements and accomplishments
- Keep it professional and concise
- Return the modified resume text directly"""
        
        prompt = f"""Tailor this resume for the following job:

JOB DESCRIPTION:
{job_description}

JOB REQUIREMENTS:
{job_requirements if job_requirements else "Not provided"}

ORIGINAL RESUME:
{base_resume}

Modify the resume to:
1. Highlight relevant skills and experiences
2. Use keywords from the job description
3. Emphasize achievements that match the role
4. Maintain truthfulness - do not add false information
5. Keep the same format and structure

Return the tailored resume:"""
        
        try:
            tailored_resume = self.ollama_client.invoke(
                prompt,
                model=self.model,
                system_prompt=system_prompt
            )
            
            if tailored_resume:
                return tailored_resume.strip()
            else:
                return base_resume  # Return original if generation fails
        
        except Exception as e:
            print(f"      ⚠️  Resume tailoring failed: {e}")
            return base_resume  # Return original on error
    
    def generate_resume_summary(self, resume_text: str, job_description: str) -> str:
        """
        Generate a tailored resume summary/objective for a job
        
        Args:
            resume_text: Full resume text
            job_description: Job description
        
        Returns:
            Tailored summary statement
        """
        system_prompt = """You are a resume writer. Create a concise, professional summary statement (2-3 sentences) that highlights relevant experience for a specific job."""
        
        prompt = f"""Create a professional resume summary (2-3 sentences) for this job:

JOB DESCRIPTION:
{job_description}

CANDIDATE'S RESUME:
{resume_text[:1000]}

Write a compelling summary that:
1. Highlights relevant experience and skills
2. Matches the job requirements
3. Is concise (2-3 sentences)
4. Is professional and impactful

Summary:"""
        
        try:
            summary = self.ollama_client.invoke(
                prompt,
                model=self.model,
                system_prompt=system_prompt
            )
            
            return summary.strip() if summary else ""
        except Exception as e:
            print(f"      ⚠️  Summary generation failed: {e}")
            return ""
    
    def extract_keywords(self, job_description: str) -> list:
        """
        Extract keywords from job description for resume optimization
        
        Args:
            job_description: Job description text
        
        Returns:
            List of important keywords
        """
        system_prompt = """You are a job analysis tool. Extract important keywords and skills from job descriptions."""
        
        prompt = f"""Extract the most important keywords, skills, and technologies from this job description. Return them as a comma-separated list:

JOB DESCRIPTION:
{job_description}

Keywords:"""
        
        try:
            response = self.ollama_client.invoke(
                prompt,
                model=self.model,
                system_prompt=system_prompt
            )
            
            if response:
                keywords = [kw.strip() for kw in response.split(',')]
                return keywords[:20]  # Limit to top 20 keywords
            return []
        except Exception as e:
            print(f"      ⚠️  Keyword extraction failed: {e}")
            return []

