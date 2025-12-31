"""
Main Entry Point - Multi-Agent Job Application System
"""
import os
import sys
import json
import time
from pathlib import Path

# Add current directory to path
sys.path.insert(0, str(Path(__file__).parent))

from agents.orchestrator import OrchestratorAgent
from agent.resume_parser import ResumeParser
from agent.keyword_generator import KeywordGenerator
from agent.ollama_client import OllamaClient


def load_config(config_path: str = "config.json") -> dict:
    """Load configuration from JSON file"""
    if not os.path.exists(config_path):
        raise FileNotFoundError(f"Configuration file not found: {config_path}")
    
    with open(config_path, 'r', encoding='utf-8') as f:
        config = json.load(f)
    
    # Validate configuration
    validate_config(config)
    
    return config


def validate_config(config: dict):
    """Validate configuration and provide helpful warnings"""
    warnings = []
    
    # Check required fields
    if not config.get("job_titles"):
        warnings.append("⚠️  No job_titles specified in config")
    if not config.get("locations"):
        warnings.append("⚠️  No locations specified in config")
    if not config.get("resume_path"):
        warnings.append("⚠️  No resume_path specified in config")
    elif not os.path.exists(config.get("resume_path")):
        warnings.append(f"⚠️  Resume file not found: {config.get('resume_path')}")
    
    # Check browser settings
    browser_config = config.get("browser", {})
    if browser_config.get("timeout", 30000) < 60000:
        warnings.append("⚠️  Browser timeout is less than 60s - may cause timeouts on slow pages")
    
    # Check filtering settings
    filtering = config.get("filtering", {})
    if not filtering.get("avoid_ATS_only_sites", True):
        print("   ℹ️  ATS filtering is DISABLED - Workday/Greenhouse pages will be processed")
    if not filtering.get("avoid_job_boards", True):
        print("   ℹ️  Job board filtering is DISABLED - LinkedIn/Indeed pages will be processed")
    
    # Check models
    models = config.get("models", {})
    if not models.get("page_classifier"):
        warnings.append("⚠️  No page_classifier model specified")
    if not models.get("job_extractor"):
        warnings.append("⚠️  No job_extractor model specified")
    
    # Print warnings
    if warnings:
        print("\n📋 Configuration Warnings:")
        for warning in warnings:
            print(f"   {warning}")
        print()


def parse_resume(config: dict, ollama_client: OllamaClient) -> dict:
    """Parse resume using LLM"""
    resume_path = config.get("resume_path")
    if not resume_path or not os.path.exists(resume_path):
        raise FileNotFoundError(f"Resume not found: {resume_path}")
    
    print("📄 Parsing resume...")
    print()
    
    models = config.get("models", {})
    resume_parser = ResumeParser(
        ollama_client,
        model=models.get("resume_parser", "llama3.2:3b")
    )
    
    start_time = time.time()
    resume_data = resume_parser.parse(resume_path)
    elapsed = time.time() - start_time
    print(f"   ✓ Resume parsed in {elapsed:.1f}s")
    print(f"   ✓ Found {len(resume_data.get('skills', []))} skills")
    print()
    
    # Keyword Generator Integration
    if config.get("use_resume_keywords", True):
        print("🔑 Generating job keywords from resume...")
        keyword_generator = KeywordGenerator(ollama_client)
        generated_titles = keyword_generator.generate_keywords(
            resume_data, 
            config_titles=config.get("job_titles", [])
        )
        
        # Apply mode logic
        mode = config.get("keyword_mode", "hybrid")
        if mode == "resume_only":
             config["job_titles"] = generated_titles
        else:
             # Hybrid mode (already combined in generate_keywords if we passed config_titles)
             # But generate_keywords returns unique list, so we just use it
             config["job_titles"] = generated_titles
             
        print(f"   ✓ Generated/Expanded to {len(generated_titles)} job titles")
        print(f"   Keywords: {', '.join(generated_titles[:5])}...")
        print()
    
    return resume_data


def main():
    """Main entry point"""
    try:
        # Check if setup is needed
        if not check_setup():
            print("\n⚠️  Setup is required before running the agent.")
            print("Please run: python setup_wizard.py")
            return
        
        # Load configuration
        print("🔧 Loading configuration...")
        config = load_config()
        print("   ✓ Configuration loaded")
        print()
        
        # Initialize Ollama client
        print("🤖 Initializing Ollama client...")
        ollama_client = OllamaClient(
            base_url=config.get("ollama_base_url", "http://localhost:11434")
        )
        print("   ✓ Ollama client initialized")
        print()
        
        # Validate critical setup (Resume, Models)
        print("🔍 Validating setup...")
        if not os.path.exists(config.get("resume_path", "")):
             print(f"   ✗ CRITICAL: Resume file not found at: {config.get('resume_path')}")
             print("   Please update config.json with the correct path.")
             return
             
        try:
             ollama_client.list_models() # Check connection
        except Exception as e:
             print(f"   ⚠️  Warning: Could not connect to Ollama: {e}")
             print("   Ensure Ollama is running (typically on localhost:11434)")
        print("   ✓ Setup valid")
        print()
        
        # Parse resume
        resume_data = parse_resume(config, ollama_client)
        config["resume_data"] = resume_data
        
        # Override auto_apply for this run as requested by user
        config["auto_apply"] = True
        config["max_applications_per_day"] = 2
        print("🚀 Auto-apply ENABLED for this session (Limit: 2 applications)")
        
        # Ensure robust matching model
        models = config.setdefault("models", {})
        if models.get("job_matcher") == "deepseek-r1:1.5b":
             models["job_matcher"] = "llama3.2:3b"
             print("🎯 Switched Job Matcher to llama3.2:3b for better reliability")
        if models.get("scoring_agent") == "deepseek-r1:1.5b":
             models["scoring_agent"] = "llama3.2:3b"
             print("⚖️ Switched Scoring Agent to llama3.2:3b for better reliability")

        # Personal info
        config["personal_info"] = {
            "name": config.get("personal_info", {}).get("name", "Your Name"),
            "email": config.get("personal_info", {}).get("email", "your.email@example.com")
        }
        
        # Initialize orchestrator
        print("🎯 Initializing orchestrator agent...")
        orchestrator = OrchestratorAgent(config)
        print("   ✓ Orchestrator initialized")
        print()
        
        # Run autonomous agent (async)
        import asyncio
        asyncio.run(orchestrator.run())
    
    except KeyboardInterrupt:
        print("\n\n⚠️  Interrupted by user")
    except FileNotFoundError as e:
        print(f"\n\n✗ File not found: {e}")
    except Exception as e:
        print(f"\n\n✗ Error: {e}")
        import traceback
        traceback.print_exc()


def check_setup():
    """Check if setup is complete, offer to run wizard if not"""
    questions_file = Path("./config/questions.yaml")
    config_file = Path("./config.json")
    
    if not questions_file.exists() or not config_file.exists():
        print("\n" + "="*70)
        print("⚠️  SETUP NOT COMPLETE")
        print("="*70)
        print("\nIt looks like this is your first time running the agent.")
        print("You need to run the setup wizard to configure your preferences.")
        print("\nWould you like to run the setup wizard now?")
        
        response = input("\nRun setup wizard? (y/n): ").strip().lower()
        if response == 'y':
            from setup_wizard import SetupWizard
            from agent.ollama_client import OllamaClient
            
            try:
                print("\n🔌 Connecting to Ollama...")
                ollama_client = OllamaClient(base_url="http://localhost:11434")
                print("✓ Connected to Ollama\n")
                
                wizard = SetupWizard(ollama_client, model="llama3.2:3b")
                if wizard.run():
                    print("\n✅ Setup completed! You can now run the agent.")
                    return True
                else:
                    print("\n⚠️  Setup had some issues. Please check the configuration files.")
                    return False
            except Exception as e:
                print(f"\n⚠️  Error running setup wizard: {e}")
                print("You can run it manually later with: python setup_wizard.py")
                return False
        else:
            print("\n⚠️  Setup is required. Please run: python setup_wizard.py")
            return False
    
    return True


if __name__ == "__main__":
    main()

