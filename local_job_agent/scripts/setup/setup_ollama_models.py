"""
Script to pull required Ollama models
"""
import requests
import json
import time
import sys

OLLAMA_BASE_URL = "http://localhost:11434"

def pull_model(model_name):
    """Pull a model from Ollama"""
    print(f"📥 Pulling model: {model_name}...")
    
    try:
        response = requests.post(
            f"{OLLAMA_BASE_URL}/api/pull",
            json={"name": model_name},
            stream=True,
            timeout=300
        )
        
        if response.status_code == 200:
            for line in response.iter_lines():
                if line:
                    try:
                        data = json.loads(line)
                        if "status" in data:
                            print(f"  {data['status']}")
                        if "completed" in data and data.get("completed") == 100:
                            print(f"  ✅ {model_name} downloaded successfully!")
                            return True
                    except:
                        pass
            return True
        else:
            print(f"  ❌ Error: {response.status_code}")
            return False
    except Exception as e:
        print(f"  ❌ Error pulling {model_name}: {e}")
        return False

def check_model_exists(model_name):
    """Check if a model exists"""
    try:
        response = requests.get(f"{OLLAMA_BASE_URL}/api/tags", timeout=5)
        if response.status_code == 200:
            models = response.json().get("models", [])
            model_names = [m.get("name", "") for m in models]
            return model_name in model_names
    except:
        pass
    return False

def main():
    """Pull all required models"""
    required_models = [
        "phi-3-mini",
        "llama3.2:3b",
        "llama3.1:8b"
    ]
    
    print("="*60)
    print("Ollama Model Setup")
    print("="*60)
    
    # Check if Ollama is running
    try:
        response = requests.get(f"{OLLAMA_BASE_URL}/api/tags", timeout=5)
        if response.status_code != 200:
            print("❌ Ollama is not running. Please start Ollama first.")
            return 1
    except:
        print("❌ Cannot connect to Ollama. Make sure Ollama is running.")
        print("   Start Ollama: ollama serve")
        return 1
    
    print("✅ Ollama is running\n")
    
    # Check and pull models
    for model in required_models:
        if check_model_exists(model):
            print(f"✅ {model} already installed")
        else:
            success = pull_model(model)
            if not success:
                print(f"⚠️  Failed to pull {model}, but continuing...")
        print()
    
    # Verify all models
    print("="*60)
    print("Verifying installed models...")
    try:
        response = requests.get(f"{OLLAMA_BASE_URL}/api/tags", timeout=5)
        if response.status_code == 200:
            models = response.json().get("models", [])
            model_names = [m.get("name", "") for m in models]
            print(f"Installed models: {', '.join(model_names) if model_names else 'None'}")
            
            missing = [m for m in required_models if m not in model_names]
            if missing:
                print(f"\n⚠️  Missing models: {', '.join(missing)}")
                print("You may need to pull them manually or the agent will use fallbacks.")
            else:
                print("\n✅ All required models are installed!")
    except Exception as e:
        print(f"Error verifying models: {e}")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())

