"""
Query matched jobs from database
"""
import sqlite3
import json

def query_matched_jobs(db_path: str = "./logs/applications.db", min_match_score: float = 0.0):
    """Query matched jobs from database"""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    # Get total jobs
    cursor.execute("SELECT COUNT(*) FROM applications")
    total_jobs = cursor.fetchone()[0]
    
    # Get jobs with match_score
    cursor.execute("SELECT COUNT(*) FROM applications WHERE match_score IS NOT NULL")
    jobs_with_match_score = cursor.fetchone()[0]
    
    # Get matched jobs (with different thresholds)
    cursor.execute("SELECT COUNT(*) FROM applications WHERE match_score >= ?", (min_match_score,))
    matched_count = cursor.fetchone()[0]
    
    # Get matched jobs with match_score >= 0.7 (standard threshold)
    cursor.execute("SELECT COUNT(*) FROM applications WHERE match_score >= 0.7")
    matched_70_count = cursor.fetchone()[0]
    
    # Get matched jobs with match_score >= 0.8
    cursor.execute("SELECT COUNT(*) FROM applications WHERE match_score >= 0.8")
    matched_80_count = cursor.fetchone()[0]
    
    # Get match score statistics
    cursor.execute("""
        SELECT 
            COUNT(*) as count,
            MIN(match_score) as min_score,
            MAX(match_score) as max_score,
            AVG(match_score) as avg_score
        FROM applications 
        WHERE match_score IS NOT NULL
    """)
    stats = cursor.fetchone()
    
    # Get sample of matched jobs
    cursor.execute("""
        SELECT job_title, company, location, match_score, score, source
        FROM applications 
        WHERE match_score >= ?
        ORDER BY match_score DESC
        LIMIT 10
    """, (min_match_score,))
    sample_jobs = [dict(row) for row in cursor.fetchall()]
    
    conn.close()
    
    return {
        "total_jobs": total_jobs,
        "jobs_with_match_score": jobs_with_match_score,
        "matched_jobs": matched_count,
        "matched_jobs_70": matched_70_count,
        "matched_jobs_80": matched_80_count,
        "match_score_stats": {
            "count": stats[0],
            "min": round(stats[1], 3) if stats[1] else 0,
            "max": round(stats[2], 3) if stats[2] else 0,
            "avg": round(stats[3], 3) if stats[3] else 0
        },
        "sample_jobs": sample_jobs
    }

def print_results(results: dict, min_match_score: float):
    """Print formatted results"""
    print("\n" + "="*70)
    print("📊 MATCHED JOBS QUERY RESULTS")
    print("="*70)
    print(f"\nTotal Jobs in Database: {results['total_jobs']}")
    print(f"Jobs with Match Score: {results['jobs_with_match_score']}")
    print(f"\n📈 Matched Jobs Count (match_score >= {min_match_score:.1f}): {results['matched_jobs']}")
    print(f"📈 Matched Jobs Count (match_score >= 0.7): {results['matched_jobs_70']}")
    print(f"📈 Matched Jobs Count (match_score >= 0.8): {results['matched_jobs_80']}")
    
    stats = results['match_score_stats']
    print(f"\n📊 Match Score Statistics:")
    print(f"   Average: {stats['avg']:.3f}")
    print(f"   Range: {stats['min']:.3f} - {stats['max']:.3f}")
    
    if results['sample_jobs']:
        print(f"\n📋 Sample Matched Jobs (Top 10 by match_score):")
        print("-"*70)
        for idx, job in enumerate(results['sample_jobs'], 1):
            title = job.get('job_title', 'N/A')[:40]
            company = job.get('company', 'N/A')[:25]
            location = job.get('location', 'N/A')[:20]
            match_score = job.get('match_score', 0)
            score = job.get('score', 0)
            source = job.get('source', 'N/A')
            print(f"{idx:2}. {title:40} | {company:25} | {location:20}")
            print(f"    Match Score: {match_score:.3f} | Score: {score} | Source: {source}")
    
    print("="*70 + "\n")

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Query matched jobs from database')
    parser.add_argument('--db', default='./logs/applications.db', help='Database path')
    parser.add_argument('--min-score', type=float, default=0.0, help='Minimum match score threshold (default: 0.0)')
    
    args = parser.parse_args()
    
    results = query_matched_jobs(args.db, args.min_score)
    print_results(results, args.min_score)

