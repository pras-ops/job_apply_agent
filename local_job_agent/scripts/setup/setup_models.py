"""
Script to download required Ollama models
"""
import subprocess
import sys
import os
from pathlib import Path

def find_ollama_executable():
    """Find Ollama executable on Windows"""
    # Try common Windows paths
    possible_paths = [
        "ollama",  # If in PATH
        r"C:\Users\{}\AppData\Local\Programs\Ollama\ollama.exe".format(os.getenv("USERNAME", "")),
        r"C:\Program Files\Ollama\ollama.exe",
        r"C:\Program Files (x86)\Ollama\ollama.exe",
    ]
    
    for path in possible_paths:
        try:
            # Test if it works
            result = subprocess.run(
                [path, "--version"],
                capture_output=True,
                text=True,
                timeout=5
            )
            if result.returncode == 0:
                return path
        except (FileNotFoundError, subprocess.TimeoutExpired, subprocess.CalledProcessError):
            continue
    
    return None

def pull_model(model_name: str, ollama_path: str):
    """Pull an Ollama model"""
    print(f"📥 Pulling {model_name}...")
    try:
        # Use UTF-8 encoding to handle Unicode characters properly
        result = subprocess.run(
            [ollama_path, "pull", model_name],
            capture_output=True,
            text=True,
            encoding='utf-8',
            errors='replace',  # Replace problematic characters instead of failing
            check=True
        )
        print(f"   ✓ {model_name} downloaded successfully")
        if result.stdout:
            # Only print first few lines to avoid clutter
            lines = result.stdout.strip().split('\n')
            for line in lines[:3]:  # Print first 3 lines
                if line.strip():
                    print(f"   {line}")
        return True
    except subprocess.CalledProcessError as e:
        error_msg = e.stderr if e.stderr else e.stdout
        print(f"   ✗ Failed to download {model_name}")
        if error_msg:
            print(f"   Error: {error_msg.strip()}")
        return False
    except Exception as e:
        print(f"   ✗ Error: {str(e)}")
        return False

def main():
    """Download all required models"""
    print("🤖 Downloading Required Ollama Models\n")
    
    # Find Ollama executable
    print("🔍 Looking for Ollama...")
    ollama_path = find_ollama_executable()
    
    if not ollama_path:
        print("   ✗ Ollama not found in PATH or common locations")
        print("\n📋 Please do one of the following:")
        print("   1. Add Ollama to your PATH:")
        print("      - Find Ollama installation (usually in AppData\\Local\\Programs\\Ollama)")
        print("      - Add it to Windows PATH environment variable")
        print("   2. Or run Ollama commands manually:")
        print("      ollama pull deepseek-r1:1.5b")
        print("      ollama pull llama3.2:3b")
        print("      ollama pull llama3.1:8b")
        print("\n   3. Or install Ollama if not installed:")
        print("      https://ollama.ai/download")
        sys.exit(1)
    
    print(f"   ✓ Found Ollama at: {ollama_path}\n")
    
    # Check if Ollama service is running
    try:
        result = subprocess.run(
            [ollama_path, "list"],
            capture_output=True,
            text=True,
            encoding='utf-8',
            errors='replace',
            timeout=10
        )
        if result.returncode != 0:
            print("⚠️  Warning: Ollama service might not be running")
            print("   Try running: ollama serve")
            print("   Or start Ollama from the Start Menu\n")
    except Exception as e:
        print(f"⚠️  Warning: Could not verify Ollama service: {e}\n")
    
    # Required models from config
    models = [
        "deepseek-r1:1.5b",    # Navigation and basic operations
        "llama3.2:3b",          # Job extraction
        "llama3.1:8b"           # Cover letter generation (optional)
    ]
    
    success_count = 0
    for model in models:
        if pull_model(model, ollama_path):
            success_count += 1
        print()
    
    print(f"✅ Downloaded {success_count}/{len(models)} models")
    
    if success_count < len(models):
        print("\n⚠️  Some models failed to download. Please check:")
        print("   1. Ollama service is running (ollama serve or start from Start Menu)")
        print("   2. You have internet connection")
        print("   3. Model names are correct")
        print("   4. You have enough disk space")
        print("\n💡 You can also download models manually:")
        print(f"   {ollama_path} pull deepseek-r1:1.5b")
        print(f"   {ollama_path} pull llama3.2:3b")
        print(f"   {ollama_path} pull llama3.1:8b")
        if success_count == 0:
            sys.exit(1)

if __name__ == "__main__":
    main()

