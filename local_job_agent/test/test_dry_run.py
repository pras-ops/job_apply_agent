"""
Dry-run test to validate the agent logic without requiring Ollama or browser
"""
import json
import os
import sys
from unittest.mock import Mock, patch, MagicMock

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def create_dummy_resume():
    """Create a dummy resume text file (we'll simulate PDF)"""
    resume_text = """
    John Doe
    Software Engineer
    
    Email: john.doe@example.com
    Phone: +1-234-567-8900
    
    SUMMARY
    Experienced software engineer with 5 years of experience in web development.
    Specialized in React, JavaScript, TypeScript, and Node.js.
    
    SKILLS
    - React
    - JavaScript
    - TypeScript
    - Node.js
    - Python
    - AWS
    - Docker
    
    EXPERIENCE
    Senior Frontend Developer | Tech Corp | 2020 - Present
    - Developed and maintained React applications
    - Led team of 3 developers
    - Implemented CI/CD pipelines
    
    Software Engineer | Startup Inc | 2018 - 2020
    - Built web applications using JavaScript
    - Collaborated with cross-functional teams
    
    EDUCATION
    Bachelor of Science in Computer Science
    University of Technology | 2014 - 2018
    """
    
    # Create a simple text file as resume (simulating PDF)
    with open("test_resume.txt", "w") as f:
        f.write(resume_text)
    
    print("✓ Created dummy resume file")

def test_agent_initialization():
    """Test if agent can be initialized"""
    print("\n" + "="*50)
    print("Testing Agent Initialization")
    print("="*50)
    
    try:
        from agent.ollama_client import OllamaClient
        from agent.search_agent import SearchAgent
        from agent.page_classifier import PageClassifier
        from agent.job_extractor import JobExtractor
        from agent.resume_parser import ResumeParser
        from agent.job_matcher import JobMatcher
        from agent.application_generator import ApplicationGenerator
        from agent.browser_agent import BrowserAgent
        from agent.logger import ApplicationLogger
        
        # Mock Ollama client
        ollama_client = OllamaClient()
        print("✓ OllamaClient initialized")
        
        # Test search agent
        search_agent = SearchAgent(
            ollama_client,
            ["Frontend Developer"],
            ["Remote"],
            model="phi-3-mini"
        )
        print("✓ SearchAgent initialized")
        
        # Test page classifier
        page_classifier = PageClassifier(ollama_client)
        print("✓ PageClassifier initialized")
        
        # Test job extractor
        job_extractor = JobExtractor(ollama_client)
        print("✓ JobExtractor initialized")
        
        # Test resume parser
        resume_parser = ResumeParser(ollama_client)
        print("✓ ResumeParser initialized")
        
        # Test logger
        logger = ApplicationLogger(log_format="json")
        print("✓ ApplicationLogger initialized")
        
        return True
    except Exception as e:
        print(f"✗ Error initializing agents: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_config_loading():
    """Test config loading"""
    print("\n" + "="*50)
    print("Testing Configuration Loading")
    print("="*50)
    
    try:
        if not os.path.exists("config.json"):
            print("✗ config.json not found")
            return False
        
        with open("config.json", "r") as f:
            config = json.load(f)
        
        required_keys = [
            "job_titles", "locations", "resume_path", 
            "ollama_base_url", "models", "personal_info"
        ]
        
        for key in required_keys:
            if key not in config:
                print(f"✗ Missing key: {key}")
                return False
        
        print("✓ Config loaded successfully")
        print(f"  Job titles: {config['job_titles']}")
        print(f"  Locations: {config['locations']}")
        print(f"  Resume path: {config['resume_path']}")
        return True
    except Exception as e:
        print(f"✗ Error loading config: {e}")
        return False

def test_mock_ollama_responses():
    """Test with mocked Ollama responses"""
    print("\n" + "="*50)
    print("Testing with Mocked Ollama Responses")
    print("="*50)
    
    try:
        from agent.ollama_client import OllamaClient
        from agent.search_agent import SearchAgent
        
        # Create mock client
        ollama_client = OllamaClient()
        search_agent = SearchAgent(
            ollama_client,
            ["Frontend Developer"],
            ["Remote"],
            model="phi-3-mini"
        )
        
        # Mock the invoke method
        with patch.object(ollama_client, 'invoke', return_value="Frontend Developer Remote careers\nSoftware Engineer Remote jobs"):
            queries = search_agent.generate_search_queries(num_queries=2)
            print(f"✓ Generated queries: {queries}")
            assert len(queries) > 0, "Should generate at least one query"
        
        # Test page classifier with mock
        from agent.page_classifier import PageClassifier
        page_classifier = PageClassifier(ollama_client)
        
        mock_classification = {
            "is_career_page": True,
            "confidence": 0.9,
            "signals": ["job listings", "apply buttons"],
            "reasoning": "Contains job postings"
        }
        
        with patch.object(ollama_client, 'invoke_json', return_value=mock_classification):
            result = page_classifier.classify("Job listings and apply buttons", "https://example.com/careers")
            print(f"✓ Page classification: {result}")
            assert result["is_career_page"] == True
        
        return True
    except Exception as e:
        print(f"✗ Error in mock tests: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_logger():
    """Test logger functionality"""
    print("\n" + "="*50)
    print("Testing Logger")
    print("="*50)
    
    try:
        from agent.logger import ApplicationLogger
        
        logger = ApplicationLogger(log_format="json")
        
        # Test logging
        test_data = {
            "job_title": "Frontend Developer",
            "company": "Test Corp",
            "job_url": "https://example.com/job",
            "status": "submitted",
            "match_score": 0.85,
            "timestamp": "2025-01-12T10:00:00",
            "reason": "Test application"
        }
        
        logger.log_application(test_data)
        print("✓ Application logged")
        
        # Test retrieval
        count = logger.get_application_count_today()
        print(f"✓ Applications today: {count}")
        
        return True
    except Exception as e:
        print(f"✗ Error testing logger: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Run all dry-run tests"""
    print("="*50)
    print("Local AI Job Auto-Apply Agent - Dry Run Test")
    print("="*50)
    
    # Create dummy resume
    create_dummy_resume()
    
    results = []
    
    results.append(("Agent Initialization", test_agent_initialization()))
    results.append(("Config Loading", test_config_loading()))
    results.append(("Mock Ollama Responses", test_mock_ollama_responses()))
    results.append(("Logger", test_logger()))
    
    print("\n" + "="*50)
    print("Test Results:")
    print("="*50)
    
    all_passed = True
    for name, passed in results:
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"{name}: {status}")
        if not passed:
            all_passed = False
    
    print("="*50)
    if all_passed:
        print("✅ All dry-run tests passed!")
        print("\nNext steps:")
        print("1. Install Ollama and pull models: ollama pull phi-3-mini")
        print("2. Start Ollama: ollama serve")
        print("3. Create a real resume PDF")
        print("4. Run: python main.py")
    else:
        print("❌ Some tests failed. Please fix the issues above.")
    
    return 0 if all_passed else 1

if __name__ == "__main__":
    sys.exit(main())

