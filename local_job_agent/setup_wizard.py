"""
Interactive Setup Wizard - Uses LLM to ask questions based on resume
"""
import os
import json
import yaml
from pathlib import Path
from typing import Dict, Any, Optional
from agent.ollama_client import OllamaClient
from agent.resume_parser import ResumeParser

class SetupWizard:
    """
    Interactive setup wizard that asks questions based on resume
    """
    
    def __init__(self, ollama_client: OllamaClient, model: str = "llama3.2:3b"):
        """
        Initialize setup wizard
        
        Args:
            ollama_client: Ollama client instance
            model: Model to use for asking questions
        """
        self.ollama_client = ollama_client
        self.model = model
        self.resume_parser = ResumeParser(ollama_client, model)
        self.answers = {}
        self.resume_data = {}
    
    def run(self):
        """Run the interactive setup wizard"""
        print("\n" + "="*70)
        print("🚀 JOB APPLICATION AGENT - SETUP WIZARD")
        print("="*70)
        print("\nThis wizard will help you configure the job application agent.")
        print("It will ask questions based on your resume and preferences.\n")
        
        # Step 1: Get resume
        resume_path = self._get_resume_path()
        if not resume_path:
            print("\n⚠️  Resume is required. Exiting setup.")
            return False
        
        # Step 2: Parse resume
        print("\n📄 Parsing your resume...")
        try:
            self.resume_data = self.resume_parser.parse(resume_path)
        except Exception as e:
            print(f"⚠️  Error parsing resume: {e}")
            # Try parse_resume if parse doesn't exist
            try:
                self.resume_data = self.resume_parser.parse_resume(resume_path)
            except:
                self.resume_data = {}
        
        if not self.resume_data:
            print("⚠️  Failed to parse resume. Continuing with manual questions...")
        else:
            print("✓ Resume parsed successfully!")
            print(f"  - Name: {self.resume_data.get('name', 'N/A')}")
            print(f"  - Skills: {', '.join(self.resume_data.get('skills', [])[:5])}...")
        
        # Step 3: Ask questions using LLM
        print("\n🤖 Asking questions based on your resume...\n")
        questions = self._generate_questions()
        
        # Step 4: Ask questions interactively
        print("="*70)
        print("📋 PLEASE ANSWER THE FOLLOWING QUESTIONS")
        print("="*70 + "\n")
        
        for question in questions:
            answer = self._ask_question(question)
            if answer:
                self.answers[question["key"]] = answer
        
        # Step 5: Ask location and job preferences
        print("\n" + "="*70)
        print("📍 LOCATION AND JOB PREFERENCES")
        print("="*70 + "\n")
        
        location = input("Preferred job location(s) (comma-separated, e.g., 'Bangalore, Remote'): ").strip()
        if location:
            self.answers["preferred_locations"] = [loc.strip() for loc in location.split(",")]
        
        job_titles = input("Job titles you're looking for (comma-separated): ").strip()
        if job_titles:
            self.answers["job_titles"] = [title.strip() for title in job_titles.split(",")]
        
        # Step 6: Additional form-filling questions
        print("\n" + "="*70)
        print("📝 FORM FILLING INFORMATION")
        print("="*70)
        print("\nThese answers will be used to automatically fill job application forms.\n")
        
        additional_questions = [
            {
                "question": "Do you have work authorization in your target country? (Yes/No)",
                "key": "work_authorization",
                "type": "text"
            },
            {
                "question": "Do you require visa sponsorship? (Yes/No)",
                "key": "visa_sponsorship",
                "type": "text"
            },
            {
                "question": "How many years of professional experience do you have? (number)",
                "key": "years_experience",
                "type": "number"
            },
            {
                "question": "Are you willing to relocate? (Yes/No/If Required)",
                "key": "willing_to_relocate",
                "type": "text"
            },
            {
                "question": "What is your expected salary range? (e.g., 'Based on market rate' or '$X - $Y')",
                "key": "expected_salary",
                "type": "text"
            },
            {
                "question": "What is your notice period? (e.g., '2 weeks', '1 month')",
                "key": "notice_period",
                "type": "text"
            },
            {
                "question": "When can you start? (e.g., 'Immediately', '2 weeks')",
                "key": "availability",
                "type": "text"
            },
        ]
        
        form_answers = {}
        for q in additional_questions:
            answer = input(f"\n{q['question']}: ").strip()
            if answer:
                form_answers[q["key"]] = answer
        
        # Step 7: Save configuration
        print("\n" + "="*70)
        print("💾 SAVING CONFIGURATION")
        print("="*70 + "\n")
        
        success = self._save_configuration(form_answers)
        
        if success:
            print("\n✅ Setup completed successfully!")
            print("\nConfiguration files created:")
            print("  - config.json (updated)")
            print("  - config/questions.yaml (created)")
            print("\nYou can now run the job application agent!")
            return True
        else:
            print("\n⚠️  Some errors occurred while saving. Please check the files manually.")
            return False
    
    def _get_resume_path(self) -> Optional[str]:
        """Get resume path from user"""
        print("Please provide the path to your resume file:")
        print("  (Supported formats: .txt, .pdf, .docx)")
        
        while True:
            resume_path = input("\nResume file path: ").strip().strip('"').strip("'")
            
            if not resume_path:
                print("⚠️  Resume path cannot be empty. Please try again.")
                continue
            
            # Expand user path (~)
            resume_path = os.path.expanduser(resume_path)
            
            if not os.path.exists(resume_path):
                print(f"⚠️  File not found: {resume_path}")
                retry = input("Try again? (y/n): ").strip().lower()
                if retry != 'y':
                    return None
                continue
            
            return resume_path
    
    def _generate_questions(self) -> list:
        """Generate questions based on resume using LLM"""
        if not self.resume_data:
            return []
        
        system_prompt = """You are a helpful assistant that generates relevant questions for job application setup.
Generate 3-5 important questions that would help configure a job application agent based on the resume.
Return JSON array with objects: [{"question": "...", "key": "question_key", "type": "text"}]
Focus on questions about skills, experience, preferences that aren't already in the resume."""
        
        resume_summary = f"""
Name: {self.resume_data.get('name', 'N/A')}
Skills: {', '.join(self.resume_data.get('skills', [])[:10])}
Experience: {self.resume_data.get('experience_years', 0)} years
Summary: {self.resume_data.get('summary', '')[:200]}
"""
        
        prompt = f"""Based on this resume, generate 3-5 questions that would help set up a job application agent:

{resume_summary}

Generate questions about:
- Preferred technologies/frameworks (if multiple options)
- Industry preferences
- Company size preferences
- Remote work preferences (if not clear)
- Any other relevant preferences

Return JSON array format:
[{{"question": "Question text?", "key": "question_key", "type": "text"}}]"""
        
        try:
            result = self.ollama_client.invoke_json(
                prompt,
                model=self.model,
                system_prompt=system_prompt
            )
            
            if isinstance(result, list):
                return result
            elif isinstance(result, dict) and "questions" in result:
                return result["questions"]
            else:
                return []
        except Exception as e:
            print(f"      ⚠️  Could not generate LLM questions: {e}")
            return []
    
    def _ask_question(self, question_data: Dict[str, Any]) -> Optional[str]:
        """Ask a question and get answer from user"""
        question = question_data.get("question", "")
        key = question_data.get("key", "")
        q_type = question_data.get("type", "text")
        
        while True:
            answer = input(f"{question}: ").strip()
            
            if not answer:
                skip = input("  (Leave empty to skip) Skip this question? (y/n): ").strip().lower()
                if skip == 'y':
                    return None
                continue
            
            # Validate answer type
            if q_type == "number":
                try:
                    float(answer)
                except ValueError:
                    print("  ⚠️  Please enter a valid number.")
                    continue
            
            return answer
    
    def _save_configuration(self, form_answers: Dict[str, Any]) -> bool:
        """Save configuration to files"""
        success = True
        
        # 1. Update config.json
        try:
            config_path = Path("./config.json")
            if config_path.exists():
                with open(config_path, 'r') as f:
                    config = json.load(f)
            else:
                config = {}
            
            # Update personal info
            if "personal_info" not in config:
                config["personal_info"] = {}
            
            if self.resume_data.get("name"):
                config["personal_info"]["name"] = self.resume_data["name"]
            if self.resume_data.get("email"):
                config["personal_info"]["email"] = self.resume_data["email"]
            if self.resume_data.get("phone"):
                config["personal_info"]["phone"] = self.resume_data["phone"]
            
            # Update job preferences
            if "job_titles" in self.answers:
                config["job_titles"] = self.answers["job_titles"]
            if "preferred_locations" in self.answers:
                config["locations"] = self.answers["preferred_locations"]
            
            # Update resume path (if we can determine it)
            if "resume_path" not in config:
                # User should set this manually or we can ask
                pass
            
            with open(config_path, 'w') as f:
                json.dump(config, f, indent=2)
            
            print("✓ Updated config.json")
        except Exception as e:
            print(f"✗ Error updating config.json: {e}")
            success = False
        
        # 2. Create/Update questions.yaml
        try:
            questions_path = Path("./config/questions.yaml")
            questions_dir = questions_path.parent
            questions_dir.mkdir(parents=True, exist_ok=True)
            
            questions_data = {
                "questions": {},
                "patterns": [],
                "multi_choice": {},
                "defaults": {
                    "text": "Please see my resume for details",
                    "select": "",
                    "checkbox": False,
                    "number": ""
                },
                "ai_fallback": {
                    "enabled": True,
                    "model": "llama3.2:3b",
                    "max_length": 100
                }
            }
            
            # Load existing if exists
            if questions_path.exists():
                with open(questions_path, 'r') as f:
                    existing = yaml.safe_load(f) or {}
                    questions_data.update(existing)
            
            # Add form answers to questions
            question_mappings = {
                "work_authorization": "Do you have work authorization to work in the United States?",
                "visa_sponsorship": "Do you require visa sponsorship?",
                "willing_to_relocate": "Are you willing to relocate?",
                "expected_salary": "What is your expected salary?",
                "notice_period": "What is your notice period?",
                "availability": "When can you start?"
            }
            
            for key, question_text in question_mappings.items():
                if key in form_answers:
                    questions_data["questions"][question_text] = form_answers[key]
            
            # Add years of experience
            if "years_experience" in form_answers:
                questions_data["questions"]["How many years of experience do you have?"] = form_answers["years_experience"]
                questions_data["questions"]["Years of experience"] = form_answers["years_experience"]
            
            # Add pattern-based answers
            if "work_authorization" in form_answers:
                questions_data["patterns"].append({
                    "pattern": ".*authorization.*work.*",
                    "answer": "Yes" if "yes" in form_answers["work_authorization"].lower() else form_answers["work_authorization"],
                    "case_sensitive": False
                })
            
            if "visa_sponsorship" in form_answers:
                questions_data["patterns"].append({
                    "pattern": ".*visa.*sponsorship.*",
                    "answer": "No" if "no" in form_answers["visa_sponsorship"].lower() else form_answers["visa_sponsorship"],
                    "case_sensitive": False
                })
            
            # Write questions.yaml
            with open(questions_path, 'w') as f:
                yaml.dump(questions_data, f, default_flow_style=False, sort_keys=False, allow_unicode=True)
            
            print("✓ Created/Updated config/questions.yaml")
        except Exception as e:
            print(f"✗ Error creating questions.yaml: {e}")
            success = False
        
        return success


def main():
    """Main entry point for setup wizard"""
    try:
        # Initialize Ollama client
        print("🔌 Connecting to Ollama...")
        ollama_client = OllamaClient(base_url="http://localhost:11434")
        
        # Test connection
        try:
            ollama_client.invoke("test", model="llama3.2:3b")
        except Exception as e:
            print(f"\n⚠️  Could not connect to Ollama: {e}")
            print("Please make sure Ollama is running on http://localhost:11434")
            print("You can still run the setup, but LLM-based questions will be skipped.")
            return
        
        print("✓ Connected to Ollama\n")
        
        # Run wizard
        wizard = SetupWizard(ollama_client, model="llama3.2:3b")
        wizard.run()
    
    except KeyboardInterrupt:
        print("\n\n⚠️  Setup cancelled by user.")
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()

