"""
Show comprehensive summary of matched jobs
"""
import sqlite3
from collections import Counter

def get_comprehensive_summary(db_path: str = "./logs/applications.db", min_match_score: float = 0.7):
    """Get comprehensive summary of matched jobs"""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    # Get all matched jobs
    cursor.execute("""
        SELECT 
            job_title, company, location, source, status,
            match_score, score, reasoning, description
        FROM applications 
        WHERE match_score >= ?
        ORDER BY match_score DESC, score DESC
    """, (min_match_score,))
    
    jobs = [dict(row) for row in cursor.fetchall()]
    
    # Get statistics
    cursor.execute("""
        SELECT 
            COUNT(*) as count,
            MIN(match_score) as min_match,
            MAX(match_score) as max_match,
            AVG(match_score) as avg_match,
            MIN(score) as min_score,
            MAX(score) as max_score,
            AVG(score) as avg_score
        FROM applications 
        WHERE match_score >= ?
    """, (min_match_score,))
    
    stats = dict(cursor.fetchone())
    
    # Count by job title
    job_titles = [job['job_title'] for job in jobs if job['job_title']]
    title_counts = Counter(job_titles)
    
    # Count by location
    locations = [job['location'] for job in jobs if job['location']]
    location_counts = Counter(locations)
    
    # Count by source
    sources = [job['source'] for job in jobs if job['source']]
    source_counts = Counter(sources)
    
    # Score distribution
    score_ranges = {'90-100': 0, '80-89': 0, '70-79': 0, '60-69': 0, '50-59': 0, '0-49': 0}
    for job in jobs:
        score = job.get('score', 0) or 0
        if score >= 90:
            score_ranges['90-100'] += 1
        elif score >= 80:
            score_ranges['80-89'] += 1
        elif score >= 70:
            score_ranges['70-79'] += 1
        elif score >= 60:
            score_ranges['60-69'] += 1
        elif score >= 50:
            score_ranges['50-59'] += 1
        else:
            score_ranges['0-49'] += 1
    
    conn.close()
    
    return {
        'total': len(jobs),
        'stats': stats,
        'top_titles': title_counts.most_common(10),
        'top_locations': location_counts.most_common(10),
        'source_counts': dict(source_counts),
        'score_ranges': score_ranges,
        'jobs': jobs[:20]  # Top 20 for preview
    }

def print_summary(summary: dict, min_match_score: float):
    """Print comprehensive summary"""
    print("\n" + "="*80)
    print(f"COMPREHENSIVE MATCHED JOBS SUMMARY")
    print("="*80)
    
    print(f"\nTotal Matched Jobs (match_score >= {min_match_score}): {summary['total']}")
    
    stats = summary['stats']
    print(f"\nMatch Score Statistics:")
    print(f"  Average: {stats.get('avg_match', 0):.3f}")
    print(f"  Range: {stats.get('min_match', 0):.3f} - {stats.get('max_match', 0):.3f}")
    
    print(f"\nOverall Score Statistics (0-100):")
    print(f"  Average: {stats.get('avg_score', 0):.1f}")
    print(f"  Range: {stats.get('min_score', 0)} - {stats.get('max_score', 0)}")
    
    print(f"\nScore Distribution:")
    for range_name, count in summary['score_ranges'].items():
        if count > 0:
            print(f"  {range_name}: {count} jobs")
    
    if summary['top_titles']:
        print(f"\nTop Job Titles:")
        for title, count in summary['top_titles']:
            print(f"  {title}: {count} jobs")
    
    if summary['top_locations']:
        print(f"\nTop Locations:")
        for location, count in summary['top_locations']:
            print(f"  {location}: {count} jobs")
    
    if summary['source_counts']:
        print(f"\nBy Source:")
        for source, count in summary['source_counts'].items():
            print(f"  {source}: {count} jobs")
    
    print(f"\nTop 20 Matched Jobs (by match_score, then score):")
    print("-"*80)
    print(f"{'#':<4} {'Job Title':<30} {'Location':<20} {'Match':<8} {'Score':<6}")
    print("-"*80)
    
    for idx, job in enumerate(summary['jobs'], 1):
        title = (job.get('job_title', 'N/A') or 'N/A')[:28]
        location = (job.get('location', 'N/A') or 'N/A')[:18]
        match_score = job.get('match_score', 0) or 0
        score = job.get('score', 0) or 0
        print(f"{idx:<4} {title:<30} {location:<20} {match_score:<8.3f} {score:<6}")
    
    print("="*80)
    print(f"\nExported Files Available:")
    print(f"  - matched_jobs_full_details.txt (Complete details of all {summary['total']} jobs)")
    print(f"  - matched_jobs_complete.csv (CSV format for Excel)")
    print("="*80 + "\n")

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Show comprehensive summary of matched jobs')
    parser.add_argument('--db', default='./logs/applications.db', help='Database path')
    parser.add_argument('--min-score', type=float, default=0.7, help='Minimum match score threshold (default: 0.7)')
    
    args = parser.parse_args()
    
    summary = get_comprehensive_summary(args.db, args.min_score)
    print_summary(summary, args.min_score)

