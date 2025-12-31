"""
Resume Parser - Uses LLM to parse and extract information from resume
"""
import os
import re
from typing import Dict, Any, Optional
from pathlib import Path
import pdfplumber
from agent.ollama_client import OllamaClient


class ResumeParser:
    """
    Parses resume PDF and extracts structured information using LLM
    """
    
    def __init__(self, ollama_client: OllamaClient, model: str = "llama3.2:3b"):
        """
        Initialize resume parser
        
        Args:
            ollama_client: Ollama client instance
            model: Model to use for parsing
        """
        self.ollama_client = ollama_client
        self.model = model
    
    def extract_text_from_pdf(self, resume_path: str) -> str:
        """
        Extract text from PDF resume or text file
        
        Args:
            resume_path: Path to resume PDF or text file
            
        Returns:
            Extracted text content
        """
        if not os.path.exists(resume_path):
            raise FileNotFoundError(f"Resume not found: {resume_path}")
        
        # If it's a text file, just read it
        if resume_path.endswith('.txt'):
            with open(resume_path, 'r', encoding='utf-8') as f:
                return f.read()
        
        text_content = []
        try:
            with pdfplumber.open(resume_path) as pdf:
                for page in pdf.pages:
                    text = page.extract_text()
                    if text:
                        text_content.append(text)
        except Exception as e:
            # Fallback to pypdf2 if pdfplumber fails
            try:
                try:
                    import PyPDF2
                except ImportError:
                    import PyPDF2 as PyPDF2
                with open(resume_path, 'rb') as file:
                    pdf_reader = PyPDF2.PdfReader(file)
                    for page in pdf_reader.pages:
                        text_content.append(page.extract_text())
            except Exception as e2:
                raise Exception(f"Failed to extract text from PDF: {str(e)}, {str(e2)}")
        
        return "\n".join(text_content)
    
    def parse(self, resume_path: str) -> Dict[str, Any]:
        """
        Parse resume and extract structured information
        
        Args:
            resume_path: Path to resume PDF
            
        Returns:
            Dictionary with parsed resume data:
            {
                "skills": List[str],
                "experience_years": int,
                "summary": str,
                "education": List[Dict],
                "work_experience": List[Dict],
                "projects": List[Dict] (optional)
            }
        """
        import time
        
        print("   📄 Step 1/3: Extracting text from resume...")
        start_time = time.time()
        
        # Extract text from PDF
        resume_text = self.extract_text_from_pdf(resume_path)
        extract_time = time.time() - start_time
        
        text_length = len(resume_text)
        print(f"      ✓ Text extracted in {extract_time:.1f}s ({text_length} characters)")
        
        print(f"   🤖 Step 2/3: Sending resume to LLM for parsing...")
        print(f"      Using model: {self.model}")
        print(f"      This may take 15-60 seconds depending on model size...")
        
        system_prompt = """You are an expert Resume Parser. Your goal is to extract every relevant detail from the resume into a structured JSON format.

CRITICAL INSTRUCTIONS:
1. Extract ALL technical and soft skills mentioned in the resume. Be exhaustive.
2. For experience_years, calculate the total years of professional experience as a number (e.g., 2.5).
3. For education and work_experience, include all entries with as much detail as possible.
4. If a section like 'projects' exists, extract them thoroughly.
5. Return ONLY a valid JSON object. No preamble, no markdown (unless inside the JSON), no think blocks.

JSON Structure:
{
  "name": "Full Name",
  "email": "email@example.com",
  "phone": "phone number",
  "skills": ["Python", "Java", "SQL", "Pandas", "AWS", ...],
  "experience_years": 2.5,
  "summary": "Professional summary...",
  "education": [{"degree": "...", "institution": "...", "year": "...", "gpa": "..."}],
  "work_experience": [{"company": "...", "role": "...", "duration": "...", "description": "..."}],
  "projects": [{"name": "...", "description": "...", "technologies": ["...", "..."]}]
}"""
        
        prompt = f"""Parse this resume and extract structured information:

{resume_text}

Return the parsed information as JSON."""
        
        try:
            llm_start = time.time()
            print(f"      ⏳ Waiting for LLM response...")
            
            result = self.ollama_client.invoke_json(prompt, model=self.model, system_prompt=system_prompt, verbose=True)
            
            llm_time = time.time() - llm_start
            print(f"      ✓ LLM response received in {llm_time:.1f}s")
            
            print(f"   📊 Step 3/3: Processing parsed data...")
            
            # Ensure required fields exist
            parsed_data = {
                "name": result.get("name", "N/A"),
                "email": result.get("email", "N/A"),
                "phone": result.get("phone", "N/A"),
                "skills": result.get("skills", []),
                "experience_years": float(result.get("experience_years", 0)),
                "summary": result.get("summary", ""),
                "education": result.get("education", []),
                "work_experience": result.get("work_experience", []),
                "projects": result.get("projects", [])
            }
            
            # Hybrid Approach: Supplement LLM skills with basic extraction for better recall
            resume_lower = resume_text.lower()
            basic_skills = []
            tech_list = ["python", "java", "sql", "javascript", "aws", "docker", "kubernetes", "selenium", "pandas", "tableau", "excel"]
            for skill in tech_list:
                if re.search(rf"\b{skill}\b", resume_lower):
                    basic_skills.append(skill.upper() if len(skill) <= 3 else skill.title())
            
            # Merge and de-duplicate
            combined_skills = list(set(parsed_data["skills"] + basic_skills))
            parsed_data["skills"] = combined_skills
            
            skills_count = len(parsed_data["skills"])
            exp_count = len(parsed_data["work_experience"])
            edu_count = len(parsed_data["education"])
            
            print(f"      ✓ Parsed successfully:")
            print(f"         - {skills_count} skills found (combined)")
            print(f"         - {exp_count} work experience entries")
            print(f"         - {edu_count} education entries")
            print(f"         - {parsed_data['experience_years']} years of experience")
            
            total_time = time.time() - start_time
            print(f"   ✅ Resume parsing completed in {total_time:.1f}s total")
            
            return parsed_data
        except Exception as e:
            # Fallback: comprehensive basic extraction
            resume_lower = resume_text.lower()
            skills = []
            
            # Expanded tech skills list
            tech_skills = [
                "python", "java", "c\\+\\+", "sql", "javascript", "typescript", "react", "angular", "vue",
                "node", "django", "flask", "fastapi", "pandas", "numpy", "scikit-learn", "tensorflow", "pytorch",
                "aws", "azure", "gcp", "docker", "kubernetes", "jenkins", "git", "selenium", "playwright",
                "tableau", "power bi", "looker", "excel", "alteryx", "n8n", "zapier", "postgressql", "mysql", 
                "mongodb", "redis", "firebase", "lambda", "terraform", "ci/cd"
            ]
            
            import re
            for skill in tech_skills:
                # Use word boundaries for better matching
                pattern = rf"\b{skill}\b"
                if re.search(pattern, resume_lower):
                    display_name = skill.replace("\\", "").title()
                    # Custom mapping for some skills
                    mapping = {"Gcp": "GCP", "Aws": "AWS", "Sql": "SQL", "N8N": "n8n", "Ci/Cd": "CI/CD"}
                    skills.append(mapping.get(display_name, display_name))
            
            # Simple experience extraction
            exp_match = re.search(r"(\d+\.?\d*)\s*(?:\+?)\s*years?", resume_lower)
            exp_years = float(exp_match.group(1)) if exp_match else 0
            
            print(f"      ✓ Basic extraction found {len(skills)} skills and {exp_years} years experience")
            
            return {
                "skills": skills,
                "experience_years": exp_years,
                "summary": resume_text[:500] if len(resume_text) > 500 else resume_text,
                "education": [],
                "work_experience": [],
                "projects": []
            }

