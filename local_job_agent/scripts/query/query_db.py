"""
Query SQLite database while main application is running
Run this in a separate terminal: python scripts/query/query_db.py
"""
import sqlite3
import os
import sys
import time
from datetime import datetime
from typing import List, Dict, Any, Optional
from pathlib import Path

# Add parent directories to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

class DatabaseQuery:
    """Query utility for real-time database access"""
    
    def __init__(self, db_path: str = "./logs/applications.db"):
        self.db_path = db_path
        if not os.path.exists(db_path):
            print(f"⚠️  Database not found: {db_path}")
            print("   Waiting for database to be created...")
            sys.exit(1)
    
    def get_latest_jobs(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get latest discovered jobs"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT job_title, company, location, source, score, 
                   status, timestamp, reasoning
            FROM applications 
            ORDER BY timestamp DESC 
            LIMIT ?
        """, (limit,))
        
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get real-time statistics"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        stats = {}
        
        # Total jobs
        cursor.execute("SELECT COUNT(*) FROM applications")
        stats["total_jobs"] = cursor.fetchone()[0]
        
        # Jobs today
        today = datetime.now().strftime('%Y-%m-%d')
        cursor.execute("""
            SELECT COUNT(*) FROM applications 
            WHERE date(timestamp) = date(?)
        """, (today,))
        stats["jobs_today"] = cursor.fetchone()[0]
        
        # By status
        cursor.execute("""
            SELECT status, COUNT(*) 
            FROM applications 
            GROUP BY status
        """)
        stats["by_status"] = dict(cursor.fetchall())
        
        # By source
        cursor.execute("""
            SELECT source, COUNT(*) 
            FROM applications 
            GROUP BY source
        """)
        stats["by_source"] = dict(cursor.fetchall())
        
        # Score statistics
        cursor.execute("""
            SELECT 
                COUNT(*) as total,
                AVG(score) as avg_score,
                MAX(score) as max_score,
                MIN(score) as min_score
            FROM applications 
            WHERE score > 0
        """)
        row = cursor.fetchone()
        if row and row[0] > 0:
            stats["score_stats"] = {
                "total_scored": row[0],
                "avg_score": round(row[1], 1) if row[1] else 0,
                "max_score": row[2] or 0,
                "min_score": row[3] or 0
            }
        
        # Top companies
        cursor.execute("""
            SELECT company, COUNT(*) as count 
            FROM applications 
            GROUP BY company 
            ORDER BY count DESC 
            LIMIT 5
        """)
        stats["top_companies"] = list(cursor.fetchall())
        
        # Recent activity (last 5 minutes)
        cursor.execute("""
            SELECT COUNT(*) 
            FROM applications 
            WHERE timestamp > datetime('now', '-5 minutes')
        """)
        stats["recent_5min"] = cursor.fetchone()[0]
        
        conn.close()
        return stats
    
    def get_jobs_by_score(self, min_score: int = 70, limit: int = 20) -> List[Dict[str, Any]]:
        """Get high-scoring jobs"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT job_title, company, location, source, score, 
                   match_score, reasoning, timestamp
            FROM applications 
            WHERE score >= ?
            ORDER BY score DESC
            LIMIT ?
        """, (min_score, limit))
        
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]
    
    def get_jobs_by_source(self, source: str) -> List[Dict[str, Any]]:
        """Get jobs from specific source"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT job_title, company, location, score, timestamp
            FROM applications 
            WHERE source = ?
            ORDER BY timestamp DESC
        """, (source,))
        
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]
    
    def search_jobs(self, keyword: str) -> List[Dict[str, Any]]:
        """Search jobs by keyword"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT job_title, company, location, source, score, timestamp
            FROM applications 
            WHERE job_title LIKE ? OR company LIKE ?
            ORDER BY timestamp DESC
            LIMIT 50
        """, (f'%{keyword}%', f'%{keyword}%'))
        
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]


def print_statistics(stats: Dict[str, Any]):
    """Print formatted statistics"""
    print("\n" + "="*60)
    print("📊 REAL-TIME STATISTICS")
    print("="*60)
    print(f"Total Jobs: {stats.get('total_jobs', 0)}")
    print(f"Jobs Today: {stats.get('jobs_today', 0)}")
    print(f"Recent (5 min): {stats.get('recent_5min', 0)}")
    
    if stats.get('by_status'):
        print(f"\nBy Status:")
        for status, count in stats['by_status'].items():
            print(f"  {status}: {count}")
    
    if stats.get('by_source'):
        print(f"\nBy Source:")
        for source, count in stats['by_source'].items():
            print(f"  {source}: {count}")
    
    if stats.get('score_stats'):
        ss = stats['score_stats']
        print(f"\nScore Statistics:")
        print(f"  Average: {ss['avg_score']}")
        print(f"  Range: {ss['min_score']} - {ss['max_score']}")
        print(f"  Scored Jobs: {ss['total_scored']}")
    
    if stats.get('top_companies'):
        print(f"\nTop Companies:")
        for company, count in stats['top_companies']:
            print(f"  {company}: {count} jobs")
    
    print("="*60)


def print_jobs(jobs: List[Dict[str, Any]], title: str = "Jobs"):
    """Print formatted job list"""
    if not jobs:
        print(f"\n⚠️  No {title.lower()} found")
        return
    
    print(f"\n{'='*60}")
    print(f"📋 {title.upper()} ({len(jobs)} jobs)")
    print("="*60)
    
    for idx, job in enumerate(jobs, 1):
        title_str = job.get('job_title', 'N/A')
        company = job.get('company', 'N/A')
        location = job.get('location', 'N/A')
        source = job.get('source', 'N/A')
        score = job.get('score', 0)
        timestamp = job.get('timestamp', '')[:19] if job.get('timestamp') else 'N/A'
        
        print(f"\n[{idx}] {title_str}")
        print(f"    Company: {company}")
        print(f"    Location: {location}")
        print(f"    Source: {source}")
        print(f"    Score: {score}")
        print(f"    Time: {timestamp}")
        
        if job.get('reasoning'):
            reasoning = job['reasoning'][:100]
            print(f"    Reasoning: {reasoning}...")
    
    print("="*60)


def watch_mode(db_path: str, interval: int = 5):
    """Watch database in real-time"""
    query = DatabaseQuery(db_path)
    last_count = 0
    
    print("👀 Watching database for new jobs...")
    print("   Press Ctrl+C to stop\n")
    
    try:
        while True:
            stats = query.get_statistics()
            current_count = stats.get('total_jobs', 0)
            
            if current_count > last_count:
                new_jobs = current_count - last_count
                print(f"\n🆕 {new_jobs} new job(s) discovered!")
                print_statistics(stats)
                
                # Show latest jobs
                latest = query.get_latest_jobs(limit=5)
                print_jobs(latest, "Latest Jobs")
                
                last_count = current_count
            else:
                # Show status every interval
                print(f"\r⏳ Waiting... Total: {current_count} jobs | "
                      f"Recent: {stats.get('recent_5min', 0)} in last 5min", end='', flush=True)
            
            time.sleep(interval)
    
    except KeyboardInterrupt:
        print("\n\n👋 Stopped watching")


def main():
    """Main CLI interface"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Query job database in real-time')
    parser.add_argument('--db', default='./logs/applications.db', 
                       help='Database path')
    parser.add_argument('--watch', action='store_true', 
                       help='Watch mode (auto-refresh)')
    parser.add_argument('--stats', action='store_true', 
                       help='Show statistics')
    parser.add_argument('--latest', type=int, default=10, 
                       help='Show latest N jobs')
    parser.add_argument('--score', type=int, 
                       help='Show jobs with score >= N')
    parser.add_argument('--source', type=str, 
                       help='Show jobs from source (career_page, linkedin, naukri)')
    parser.add_argument('--search', type=str, 
                       help='Search jobs by keyword')
    parser.add_argument('--interval', type=int, default=5, 
                       help='Watch mode refresh interval (seconds)')
    
    args = parser.parse_args()
    
    query = DatabaseQuery(args.db)
    
    if args.watch:
        watch_mode(args.db, args.interval)
    elif args.stats:
        stats = query.get_statistics()
        print_statistics(stats)
    elif args.score is not None:
        jobs = query.get_jobs_by_score(min_score=args.score)
        print_jobs(jobs, f"Jobs with Score >= {args.score}")
    elif args.source:
        jobs = query.get_jobs_by_source(args.source)
        print_jobs(jobs, f"Jobs from {args.source}")
    elif args.search:
        jobs = query.search_jobs(args.search)
        print_jobs(jobs, f"Search Results: {args.search}")
    else:
        # Default: show latest jobs and stats
        stats = query.get_statistics()
        print_statistics(stats)
        
        latest = query.get_latest_jobs(limit=args.latest)
        print_jobs(latest, "Latest Jobs")


if __name__ == "__main__":
    main()

