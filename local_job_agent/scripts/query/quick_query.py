"""
Quick database query - Simple version for quick checks
Run from project root: python scripts/query/quick_query.py
"""
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

# Add parent directories to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

db_path = "./logs/applications.db"

try:
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    # Get latest 10 jobs
    cursor.execute("""
        SELECT job_title, company, location, source, score, timestamp
        FROM applications 
        ORDER BY timestamp DESC 
        LIMIT 10
    """)
    
    print("\n📋 Latest 10 Jobs:")
    print("="*80)
    for row in cursor.fetchall():
        print(f"{row['job_title']} @ {row['company']} | "
              f"Score: {row['score']} | Source: {row['source']}")
    
    # Get count
    cursor.execute("SELECT COUNT(*) FROM applications")
    total = cursor.fetchone()[0]
    print(f"\nTotal jobs in database: {total}")
    
    # Get today's count
    today = datetime.now().strftime('%Y-%m-%d')
    cursor.execute("""
        SELECT COUNT(*) FROM applications 
        WHERE date(timestamp) = date(?)
    """, (today,))
    today_count = cursor.fetchone()[0]
    print(f"Jobs discovered today: {today_count}")
    
    conn.close()
except FileNotFoundError:
    print(f"⚠️  Database not found: {db_path}")
    print("   Run main.py first to create the database")
except Exception as e:
    print(f"Error: {e}")

