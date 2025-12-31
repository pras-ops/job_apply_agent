"""
Quick test to verify everything works with minimal operations
"""
import json
import os
import sys
from agent.ollama_client import OllamaClient
from agent.resume_parser import ResumeParser
from agent.logger import ApplicationLogger

def test_ollama_connection():
    """Test Ollama connection"""
    print("="*60)
    print("Testing Ollama Connection")
    print("="*60)
    
    try:
        client = OllamaClient(base_url="http://localhost:11434")
        print("✓ OllamaClient created")
        
        # Quick test
        print("Testing LLM call (this may take 10-20 seconds)...")
        response = client.invoke("Say 'Hello' in one word", model="llama3.2:3b")
        print(f"✓ LLM Response: {response[:50]}")
        return True
    except Exception as e:
        print(f"✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_resume_parsing():
    """Test resume parsing"""
    print("\n" + "="*60)
    print("Testing Resume Parsing")
    print("="*60)
    
    try:
        if not os.path.exists("test_resume.txt"):
            print("✗ test_resume.txt not found")
            return False
        
        client = OllamaClient()
        parser = ResumeParser(client, model="llama3.2:3b")
        
        print("Parsing resume (this may take 15-30 seconds)...")
        resume_data = parser.parse("test_resume.txt")
        
        print(f"✓ Resume parsed successfully!")
        print(f"  Skills: {len(resume_data.get('skills', []))}")
        print(f"  Experience: {resume_data.get('experience_years', 0)} years")
        print(f"  Skills found: {', '.join(resume_data.get('skills', [])[:5])}")
        return True
    except Exception as e:
        print(f"✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_logger():
    """Test logger"""
    print("\n" + "="*60)
    print("Testing Logger")
    print("="*60)
    
    try:
        logger = ApplicationLogger(log_format="json")
        test_data = {
            "job_title": "Test Job",
            "company": "Test Corp",
            "status": "test",
            "match_score": 0.8,
            "timestamp": "2025-01-12T10:00:00"
        }
        logger.log_application(test_data)
        print("✓ Logger works")
        return True
    except Exception as e:
        print(f"✗ Error: {e}")
        return False

def main():
    """Run quick tests"""
    print("\n🚀 Quick Test - Local AI Job Agent")
    print("="*60)
    
    results = []
    
    results.append(("Ollama Connection", test_ollama_connection()))
    results.append(("Resume Parsing", test_resume_parsing()))
    results.append(("Logger", test_logger()))
    
    print("\n" + "="*60)
    print("Test Results:")
    print("="*60)
    
    for name, passed in results:
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"{name}: {status}")
    
    all_passed = all(r[1] for r in results)
    
    if all_passed:
        print("\n✅ All quick tests passed!")
        print("\nYou can now run the full agent:")
        print("  python main_fast.py  (optimized, faster version)")
        print("  python main.py       (full version)")
    else:
        print("\n⚠️  Some tests failed. Check the errors above.")
    
    return 0 if all_passed else 1

if __name__ == "__main__":
    sys.exit(main())

