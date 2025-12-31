import json
import os

config_path = "config.json"

if os.path.exists(config_path):
    try:
        with open(config_path, 'r') as f:
            config = json.load(f)
        
        config["resume_path"] = "./resume.txt"
        
        # Also ensure keyword usage is on since we just added the generator
        config["use_resume_keywords"] = True
        config["keyword_mode"] = "hybrid"
        
        with open(config_path, 'w') as f:
            json.dump(config, f, indent=2)
            
        print("✅ Successfully updated config.json with ./resume.txt")
    except Exception as e:
        print(f"❌ Failed to update config: {e}")
else:
    print("❌ config.json not found")
