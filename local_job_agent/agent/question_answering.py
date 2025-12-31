"""
Question Answering Agent - Answers form questions using database and AI
"""
import re
import yaml
from typing import Dict, Any, Optional, List
from pathlib import Path

class QuestionAnsweringAgent:
    """
    Answers application form questions using pre-defined answers or AI
    """
    
    def __init__(self, questions_file: str = "./config/questions.yaml", ollama_client=None, model: str = "llama3.1:8b"):
        """
        Initialize question answering agent
        
        Args:
            questions_file: Path to questions YAML file
            ollama_client: Ollama client for AI fallback (optional)
        """
        self.questions_file = Path(questions_file)
        self.ollama_client = ollama_client
        self.model = model
        self.questions_db = self._load_questions()
    
    def _load_questions(self) -> Dict[str, Any]:
        """Load questions database from YAML file"""
        if not self.questions_file.exists():
            print(f"      ⚠️  Questions file not found: {self.questions_file}")
            print(f"      ℹ️  Create {self.questions_file} from questions.yaml.example")
            return {
                "questions": {},
                "patterns": [],
                "multi_choice": {},
                "defaults": {"text": "Please see my resume for details"},
                "ai_fallback": {"enabled": False}
            }
        
        try:
            with open(self.questions_file, 'r', encoding='utf-8') as f:
                data = yaml.safe_load(f) or {}
            
            return {
                "questions": data.get("questions", {}),
                "patterns": data.get("patterns", []),
                "multi_choice": data.get("multi_choice", {}),
                "defaults": data.get("defaults", {"text": "Please see my resume for details"}),
                "ai_fallback": data.get("ai_fallback", {"enabled": False})
            }
        except Exception as e:
            print(f"      ⚠️  Error loading questions file: {e}")
            return {
                "questions": {},
                "patterns": [],
                "multi_choice": {},
                "defaults": {"text": "Please see my resume for details"},
                "ai_fallback": {"enabled": False}
            }
    
    def answer_question(self, question: str, question_type: str = "text", options: List[str] = None) -> Optional[str]:
        """
        Answer a question using database or AI
        
        Args:
            question: Question text
            question_type: Type of question (text, select, checkbox, number)
            options: Available options (for select/multi-choice)
        
        Returns:
            Answer string or None if should skip
        """
        question_clean = question.strip()
        
        # 1. Try direct match
        if question_clean in self.questions_db["questions"]:
            answer = self.questions_db["questions"][question_clean]
            print(f"         ✓ Found direct answer: {answer[:50]}")
            return answer
        
        # 2. Try pattern matching
        for pattern_data in self.questions_db["patterns"]:
            pattern = pattern_data.get("pattern", "")
            case_sensitive = pattern_data.get("case_sensitive", False)
            
            try:
                flags = 0 if case_sensitive else re.IGNORECASE
                if re.search(pattern, question_clean, flags):
                    answer = pattern_data.get("answer", "")
                    print(f"         ✓ Found pattern match: {answer[:50]}")
                    return answer
            except Exception as e:
                continue
        
        # 3. Try multi-choice matching
        if question_type in ["select", "checkbox"] and options:
            for key, values in self.questions_db["multi_choice"].items():
                if key.lower() in question_clean.lower():
                    # Return first matching option
                    for value in values:
                        if value in options:
                            print(f"         ✓ Found multi-choice match: {value}")
                            return value
        
        # 4. Try AI fallback
        if self.questions_db["ai_fallback"].get("enabled") and self.ollama_client:
            answer = self._ai_answer(question, question_type, options)
            if answer:
                return answer
        
        # 5. Use default
        default = self.questions_db["defaults"].get(question_type, self.questions_db["defaults"].get("text", ""))
        if default:
            print(f"         ⚠️  Using default answer: {default[:50]}")
            return default
        
        # 6. Return None to skip
        print(f"         ⚠️  No answer found for: {question[:50]}")
        return None
    
    def _ai_answer(self, question: str, question_type: str, options: List[str] = None) -> Optional[str]:
        """
        Use AI to answer unknown questions
        
        Args:
            question: Question text
            question_type: Type of question
            options: Available options
        
        Returns:
            AI-generated answer or None
        """
        if not self.ollama_client:
            return None
        
        try:
            # Use configured model or fallback to default
            model = self.model if hasattr(self, 'model') else self.questions_db["ai_fallback"].get("model", "llama3.1:8b")
            max_length = self.questions_db["ai_fallback"].get("max_length", 100)
            
            system_prompt = """You are a job application assistant. Answer application questions concisely and professionally.
Keep answers brief and relevant. For yes/no questions, answer Yes or No."""
            
            prompt = f"""Answer this job application question concisely (max {max_length} characters):

Question: {question}
Type: {question_type}"""
            
            if options:
                prompt += f"\nOptions: {', '.join(options)}"
            
            prompt += "\n\nProvide a brief, professional answer:"
            
            response = self.ollama_client.invoke(prompt, model=model, system_prompt=system_prompt)
            
            if response:
                answer = response.strip()[:max_length]
                print(f"         ✓ AI generated answer: {answer[:50]}")
                return answer
            
            return None
        except Exception as e:
            print(f"         ⚠️  AI answer generation failed: {e}")
            return None
    
    def batch_answer(self, questions: List[Dict[str, Any]]) -> Dict[str, str]:
        """
        Answer multiple questions at once
        
        Args:
            questions: List of question dicts with keys: 'question', 'type', 'options'
        
        Returns:
            Dictionary mapping questions to answers
        """
        answers = {}
        for q_data in questions:
            question = q_data.get("question", "")
            q_type = q_data.get("type", "text")
            options = q_data.get("options", [])
            
            answer = self.answer_question(question, q_type, options)
            if answer:
                answers[question] = answer
        
        return answers

