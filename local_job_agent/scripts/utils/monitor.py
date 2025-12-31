"""
Simple real-time monitor - Shows database updates every few seconds
Run this in a separate terminal while main.py is running
"""
import sqlite3
import time
import os
from datetime import datetime

db_path = "./logs/applications.db"

print("👀 Real-Time Database Monitor")
print("="*60)
print("Watching for new jobs...")
print("Press Ctrl+C to stop\n")

last_count = 0
iteration = 0

try:
    while True:
        iteration += 1
        
        if os.path.exists(db_path):
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            
            # Get total count
            cursor.execute("SELECT COUNT(*) FROM applications")
            count = cursor.fetchone()[0]
            
            # Get recent (last minute)
            cursor.execute("""
                SELECT COUNT(*) FROM applications 
                WHERE timestamp > datetime('now', '-1 minute')
            """)
            recent_1min = cursor.fetchone()[0]
            
            # Get today's count
            today = datetime.now().strftime('%Y-%m-%d')
            cursor.execute("""
                SELECT COUNT(*) FROM applications 
                WHERE date(timestamp) = date(?)
            """, (today,))
            today_count = cursor.fetchone()[0]
            
            # Get latest job
            cursor.execute("""
                SELECT job_title, company, score, timestamp
                FROM applications 
                ORDER BY timestamp DESC 
                LIMIT 1
            """)
            latest = cursor.fetchone()
            
            # Show update if count changed
            if count > last_count:
                new_jobs = count - last_count
                print(f"\n🆕 {new_jobs} NEW JOB(S) DISCOVERED!")
                if latest:
                    print(f"   Latest: {latest[0]} @ {latest[1]} (Score: {latest[2]})")
                print()
            
            # Status line
            status = f"[{iteration}] Total: {count} | Today: {today_count} | Recent (1min): {recent_1min}"
            if latest:
                status += f" | Latest: {latest[0][:30]}..."
            print(f"\r{status}", end='', flush=True)
            
            last_count = count
            conn.close()
        else:
            print(f"\r[{iteration}] ⏳ Waiting for database...", end='', flush=True)
        
        time.sleep(3)  # Update every 3 seconds

except KeyboardInterrupt:
    print("\n\n👋 Monitor stopped")

