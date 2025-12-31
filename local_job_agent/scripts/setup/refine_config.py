import json
import os

config_path = "config.json"

if os.path.exists(config_path):
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            config = json.load(f)
        
        # Update job titles
        config["job_titles"] = [
            "AI Engineer", 
            "Automation Engineer", 
            "Business Analyst (AI&Automation)", 
            "Data Analyst", 
            "Machine Learning Engineer",
            "Business Analyst", 
            "Data Analysts"
        ]
        
        # Update locations
        config["locations"] = ["Bangalore", "Hyderabad", "Chennai", "Remote"]
        
        # Ensure discovery mode is hybrid for maximum coverage
        config["discovery_mode"] = "hybrid"
        
        # Use resume keywords but in hybrid mode to keep user titles primary
        config["use_resume_keywords"] = True
        config["keyword_mode"] = "hybrid"
        
        with open(config_path, 'w', encoding='utf-8') as f:
            json.dump(config, f, indent=2)
            
        print("✅ Successfully refined config.json with specific titles and locations.")
        print(f"   Titles: {config['job_titles']}")
        print(f"   Locations: {config['locations']}")
    except Exception as e:
        print(f"❌ Failed to update config: {e}")
else:
    print("❌ config.json not found")
