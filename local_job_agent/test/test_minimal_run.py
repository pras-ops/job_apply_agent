"""
Minimal test run - tests the main flow with mocked components
"""
import json
import os
import sys
from unittest.mock import patch, MagicMock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_minimal_flow():
    """Test the minimal flow with all mocks"""
    print("="*60)
    print("Testing Minimal Flow with Mocks")
    print("="*60)
    
    try:
        # Mock all external dependencies
        with patch('agent.ollama_client.ChatOllama') as mock_chat, \
             patch('agent.browser_agent.sync_playwright') as mock_playwright:
            
            # Setup mocks
            mock_llm_response = MagicMock()
            mock_llm_response.content = '{"is_career_page": true, "confidence": 0.9, "signals": ["jobs"], "reasoning": "test"}'
            mock_chat.return_value.invoke.return_value = mock_llm_response
            
            # Mock browser
            mock_browser = MagicMock()
            mock_page = MagicMock()
            mock_page.locator.return_value.inner_text.return_value = "Job listings and apply buttons"
            mock_browser.chromium.launch.return_value.new_context.return_value.new_page.return_value = mock_page
            mock_playwright.return_value.start.return_value = mock_browser
            
            # Test imports
            from agent.ollama_client import OllamaClient
            from agent.search_agent import SearchAgent
            from agent.page_classifier import PageClassifier
            from agent.job_extractor import JobExtractor
            from agent.resume_parser import ResumeParser
            from agent.job_matcher import JobMatcher
            from agent.application_generator import ApplicationGenerator
            from agent.browser_agent import BrowserAgent
            from agent.logger import ApplicationLogger
            
            print("✓ All modules imported successfully")
            
            # Test initialization
            ollama_client = OllamaClient()
            print("✓ OllamaClient created")
            
            # Test resume parsing (with text file)
            if os.path.exists("test_resume.txt"):
                resume_parser = ResumeParser(ollama_client)
                with patch.object(ollama_client, 'invoke_json', return_value={
                    "skills": ["React", "JavaScript"],
                    "experience_years": 5,
                    "summary": "Experienced developer",
                    "education": [],
                    "work_experience": []
                }):
                    resume_data = resume_parser.parse("test_resume.txt")
                    print(f"✓ Resume parsed: {len(resume_data.get('skills', []))} skills")
                    assert "skills" in resume_data
            
            # Test search agent
            search_agent = SearchAgent(ollama_client, ["Frontend Developer"], ["Remote"])
            with patch.object(ollama_client, 'invoke', return_value="Frontend Developer Remote careers"):
                queries = search_agent.generate_search_queries(num_queries=2)
                print(f"✓ Search queries generated: {len(queries)}")
            
            # Test page classifier
            page_classifier = PageClassifier(ollama_client)
            with patch.object(ollama_client, 'invoke_json', return_value={
                "is_career_page": True,
                "confidence": 0.9,
                "signals": ["job listings"],
                "reasoning": "Contains jobs"
            }):
                result = page_classifier.classify("Job listings here", "https://example.com")
                print(f"✓ Page classified: {result['is_career_page']}")
            
            # Test job extractor
            job_extractor = JobExtractor(ollama_client)
            with patch.object(ollama_client, 'invoke_json', return_value={
                "company": "Test Corp",
                "career_page_url": "https://example.com",
                "jobs": [{"title": "Frontend Dev", "location": "Remote", "url": "/job/1"}]
            }):
                result = job_extractor.extract_jobs("Job listings", "https://example.com")
                print(f"✓ Jobs extracted: {len(result.get('jobs', []))}")
            
            # Test logger
            logger = ApplicationLogger(log_format="json")
            logger.log_application({
                "job_title": "Test Job",
                "status": "submitted",
                "match_score": 0.8,
                "timestamp": "2025-01-12T10:00:00"
            })
            print("✓ Application logged")
            
            print("\n" + "="*60)
            print("✅ All minimal flow tests passed!")
            print("="*60)
            return True
            
    except Exception as e:
        print(f"\n✗ Error in minimal flow test: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_minimal_flow()
    sys.exit(0 if success else 1)

