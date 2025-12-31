"""
Application Generator - Generates application content using LLM
"""
from typing import Dict, Any
from agent.ollama_client import OllamaClient


class ApplicationGenerator:
    """
    Generates cover letters, bios, and form answers using LLM
    """
    
    def __init__(self, ollama_client: OllamaClient, resume_data: Dict[str, Any], personal_info: Dict[str, str], model: str = "llama3.1:8b"):
        """
        Initialize application generator
        
        Args:
            ollama_client: Ollama client instance
            resume_data: Parsed resume data
            personal_info: Personal information (name, email, etc.)
            model: Model to use for generation
        """
        self.ollama_client = ollama_client
        self.resume_data = resume_data
        self.personal_info = personal_info
        self.model = model
    
    def generate_application_content(self, job: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate application content for a job
        
        Args:
            job: Job dictionary with title, description, etc.
            
        Returns:
            Dictionary with generated content:
            {
                "cover_letter": str,
                "short_bio": str,
                "form_answers": {
                    "full_name": str,
                    "email": str,
                    "experience": str,
                    "why_hire": str,
                    ...
                }
            }
        """
        job_title = job.get("title", "")
        job_description = job.get("description", "")
        company = job.get("company", "")
        
        resume_summary = self.resume_data.get("summary", "")
        resume_skills = self.resume_data.get("skills", [])
        resume_experience = self.resume_data.get("experience_years", 0)
        
        system_prompt = """You are an application content generator. Generate professional, honest application content.
Return a JSON object with:
- cover_letter: professional cover letter (2-3 paragraphs)
- short_bio: brief professional bio (2-3 sentences)
- form_answers: object with common form fields:
  - full_name: candidate's full name
  - email: candidate's email
  - experience: years of experience as string
  - why_hire: why the candidate is a good fit (2-3 sentences)
  - availability: when candidate can start
  - salary_expectations: if asked (be reasonable)
  
Important: Be honest, don't fabricate experience or skills. Base answers on the resume provided."""
        
        # Truncate for faster processing
        job_desc = job_description[:1000] if job_description else ""
        summary = resume_summary[:300] if resume_summary else ""
        
        prompt = f"""Generate application content for this job:

Job Title: {job_title}
Company: {company}
Job Description: {job_desc}

Candidate Information:
Name: {self.personal_info.get('name', 'Candidate')}
Email: {self.personal_info.get('email', '')}
Skills: {', '.join(resume_skills[:8])}
Experience: {resume_experience} years
Summary: {summary}

Generate professional, honest application content. Return as JSON."""
        
        try:
            result = self.ollama_client.invoke_json(prompt, model=self.model, system_prompt=system_prompt)
            
            # Ensure form_answers has required fields
            form_answers = result.get("form_answers", {})
            form_answers["full_name"] = form_answers.get("full_name", self.personal_info.get("name", ""))
            form_answers["email"] = form_answers.get("email", self.personal_info.get("email", ""))
            form_answers["experience"] = form_answers.get("experience", str(resume_experience))
            
            result["form_answers"] = form_answers
            
            return result
        except Exception as e:
            # Fallback: basic content
            return {
                "cover_letter": f"Dear Hiring Manager,\n\nI am writing to express my interest in the {job_title} position at {company}. With {resume_experience} years of experience and skills in {', '.join(resume_skills[:3])}, I believe I would be a great fit for this role.\n\nThank you for your consideration.",
                "short_bio": f"Experienced professional with {resume_experience} years in the field, specializing in {', '.join(resume_skills[:3])}.",
                "form_answers": {
                    "full_name": self.personal_info.get("name", ""),
                    "email": self.personal_info.get("email", ""),
                    "experience": str(resume_experience),
                    "why_hire": f"I have {resume_experience} years of experience and skills in {', '.join(resume_skills[:3])} that align with this role."
                }
            }

