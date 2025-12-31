"""
Test script to validate setup and check for issues
"""
import sys
import os

# Add parent directory to path to allow importing modules
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

def test_imports():
    """Test if all required modules can be imported"""
    print("Testing imports...")
    missing = []
    
    try:
        import playwright
        print("✓ playwright")
    except ImportError:
        missing.append("playwright")
        print("✗ playwright")
    
    try:
        from langchain_ollama import ChatOllama
        print("✓ langchain-ollama")
    except ImportError:
        missing.append("langchain-ollama")
        print("✗ langchain-ollama")
    
    try:
        import pdfplumber
        print("✓ pdfplumber")
    except ImportError:
        missing.append("pdfplumber")
        print("✗ pdfplumber")
    
    try:
        import PyPDF2
        print("✓ PyPDF2")
    except ImportError:
        missing.append("PyPDF2")
        print("✗ PyPDF2")
    
    try:
        import sqlalchemy
        print("✓ sqlalchemy")
    except ImportError:
        missing.append("sqlalchemy")
        print("✗ sqlalchemy")
    
    if missing:
        print(f"\n❌ Missing packages: {', '.join(missing)}")
        print("Install with: pip install " + " ".join(missing))
        return False
    return True

def test_agent_modules():
    """Test if agent modules can be imported"""
    print("\nTesting agent modules...")
    try:
        from agent.ollama_client import OllamaClient
        print("✓ ollama_client")
        
        from agent.search_agent import SearchAgent
        print("✓ search_agent")
        
        from agent.page_classifier import PageClassifier
        print("✓ page_classifier")
        
        from agent.job_extractor import JobExtractor
        print("✓ job_extractor")
        
        from agent.resume_parser import ResumeParser
        print("✓ resume_parser")
        
        from agent.job_matcher import JobMatcher
        print("✓ job_matcher")
        
        from agent.application_generator import ApplicationGenerator
        print("✓ application_generator")
        
        from agent.browser_agent import BrowserAgent
        print("✓ browser_agent")
        
        from agent.logger import ApplicationLogger
        print("✓ logger")
        
        return True
    except Exception as e:
        print(f"✗ Error importing agent modules: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_config():
    """Test if config file exists and is valid"""
    print("\nTesting configuration...")
    import json
    
    if not os.path.exists("config.json"):
        print("✗ config.json not found")
        return False
    
    try:
        with open("config.json", "r") as f:
            config = json.load(f)
        print("✓ config.json is valid JSON")
        
        required_keys = ["job_titles", "locations", "resume_path", "ollama_base_url"]
        for key in required_keys:
            if key not in config:
                print(f"✗ Missing config key: {key}")
                return False
        
        print("✓ All required config keys present")
        return True
    except json.JSONDecodeError as e:
        print(f"✗ Invalid JSON in config.json: {e}")
        return False
    except Exception as e:
        print(f"✗ Error reading config: {e}")
        return False

def test_ollama_connection():
    """Test Ollama connection"""
    print("\nTesting Ollama connection...")
    import requests
    
    try:
        config_path = "config.json"
        if os.path.exists(config_path):
            import json
            with open(config_path, "r") as f:
                config = json.load(f)
                base_url = config.get("ollama_base_url", "http://localhost:11434")
        else:
            base_url = "http://localhost:11434"
        
        response = requests.get(f"{base_url}/api/tags", timeout=5)
        if response.status_code == 200:
            print("✓ Ollama is running")
            models = response.json().get("models", [])
            model_names = [m.get("name", "") for m in models]
            print(f"  Available models: {', '.join(model_names) if model_names else 'None'}")
            return True
        else:
            print(f"✗ Ollama returned status {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("✗ Cannot connect to Ollama")
        print("  Make sure Ollama is running: ollama serve")
        return False
    except Exception as e:
        print(f"✗ Error connecting to Ollama: {e}")
        return False

def main():
    """Run all tests"""
    print("=" * 50)
    print("Local AI Job Auto-Apply Agent - Setup Test")
    print("=" * 50)
    
    results = []
    
    results.append(("Imports", test_imports()))
    results.append(("Agent Modules", test_agent_modules()))
    results.append(("Configuration", test_config()))
    results.append(("Ollama Connection", test_ollama_connection()))
    
    print("\n" + "=" * 50)
    print("Test Results:")
    print("=" * 50)
    
    all_passed = True
    for name, passed in results:
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"{name}: {status}")
        if not passed:
            all_passed = False
    
    print("=" * 50)
    if all_passed:
        print("✅ All tests passed! You can run: python main.py")
    else:
        print("❌ Some tests failed. Please fix the issues above.")
    
    return 0 if all_passed else 1

if __name__ == "__main__":
    sys.exit(main())

