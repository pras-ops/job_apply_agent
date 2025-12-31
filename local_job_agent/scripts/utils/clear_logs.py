"""
Utility script to clear application logs
"""
import os
import sys
import json
from pathlib import Path

def clear_logs():
    """Clear all application logs"""
    print("Clearing application logs...")
    
    # Clear JSON logs
    logs_dir = Path("./logs")
    if logs_dir.exists():
        json_files = list(logs_dir.glob("applications_*.json"))
        for log_file in json_files:
            try:
                os.remove(log_file)
                print(f"  ✓ Removed {log_file.name}")
            except Exception as e:
                print(f"  ✗ Error removing {log_file.name}: {e}")
    
    # Clear SQLite database
    db_path = "./logs/applications.db"
    if os.path.exists(db_path):
        try:
            os.remove(db_path)
            print(f"  ✓ Removed {db_path}")
        except Exception as e:
            print(f"  ✗ Error removing database: {e}")
    
    print("\n✅ Logs cleared! You can now run the agent again.")

if __name__ == "__main__":
    response = input("This will delete all application logs. Continue? (y/n): ")
    if response.lower() == 'y':
        clear_logs()
    else:
        print("Cancelled.")

