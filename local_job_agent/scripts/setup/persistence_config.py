import json
import os

config_path = "config.json"

if os.path.exists(config_path):
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            config = json.load(f)
        
        # Lower match score threshold to record EVERYTHING
        config["min_match_score"] = 0.0
        
        # Ensure SQLite logging is the default and configured
        if "logging" not in config:
            config["logging"] = {}
        config["logging"]["format"] = "sqlite"
        config["logging"]["database_path"] = "./logs/applications.db"
        
        with open(config_path, 'w', encoding='utf-8') as f:
            json.dump(config, f, indent=2)
            
        print("✅ Successfully updated config.json: min_match_score=0.0, format=sqlite")
    except Exception as e:
        print(f"❌ Failed to update config: {e}")
else:
    print("❌ config.json not found")
