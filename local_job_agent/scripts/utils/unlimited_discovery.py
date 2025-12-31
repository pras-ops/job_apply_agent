"""
Unlimited Discovery Configuration Script
Updates config.json for unlimited job discovery (no daily limits)
Run from project root: python scripts/utils/unlimited_discovery.py
"""
import json
import os
import sys
from pathlib import Path

# Get project root (parent of scripts directory)
project_root = Path(__file__).parent.parent.parent
config_path = project_root / "config.json"

if config_path.exists():
    try:
        with open(str(config_path), 'r', encoding='utf-8') as f:
            config = json.load(f)
        
        # Set a massive limit so discovery never stops due to "applications today"
        config["max_applications_per_day"] = 9999
        config["min_match_score"] = 0.0 # Already 0.0 but ensuring it
        
        # Ensure discovery mode is hybrid
        config["discovery_mode"] = "hybrid"
        
        # Explicitly disable any auto-apply flags if they exist
        if "auto_apply" in config:
            config["auto_apply"] = False
        
        with open(str(config_path), 'w', encoding='utf-8') as f:
            json.dump(config, f, indent=2)
            
        print("✅ Config updated for Unlimited Discovery: max_daily=9999, score=0.0")
    except Exception as e:
        print(f"❌ Failed to update config: {e}")
else:
    print("❌ config.json not found")
