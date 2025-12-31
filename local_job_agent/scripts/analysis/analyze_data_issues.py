"""
Analyze data quality issues in the database
Run from project root: python scripts/analysis/analyze_data_issues.py
"""
import sqlite3
import sys
from collections import Counter
from pathlib import Path

# Add parent directories to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

def analyze_data_issues(db_path: str = "./logs/applications.db"):
    """Analyze data quality issues"""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    # Get all jobs
    cursor.execute("SELECT * FROM applications")
    jobs = [dict(row) for row in cursor.fetchall()]
    
    issues = {
        'total_jobs': len(jobs),
        'empty_company': 0,
        'empty_url': 0,
        'invalid_urls': [],
        'company_in_wrong_field': [],
        'duplicate_urls': 0,
        'same_match_scores': {},
        'missing_descriptions': 0,
        'location_as_company': [],
        'non_url_urls': []
    }
    
    urls_seen = {}
    
    for job in jobs:
        # Check empty company
        company = job.get('company', '').strip()
        if not company or company == '':
            issues['empty_company'] += 1
        
        # Check empty URL
        url = job.get('job_url', '').strip()
        if not url or url == '':
            issues['empty_url'] += 1
        
        # Check for invalid URLs (not starting with http)
        if url and not url.startswith('http'):
            if url not in issues['non_url_urls']:
                issues['non_url_urls'].append(url)
        
        # Check for duplicate URLs
        if url:
            if url in urls_seen:
                issues['duplicate_urls'] += 1
            urls_seen[url] = urls_seen.get(url, 0) + 1
        
        # Check if location is in company field
        location = job.get('location', '') or ''
        location = location.strip() if location else ''
        if company and any(word in company.lower() for word in ['india', 'bangalore', 'hyderabad', 'chennai', 'madhya', 'karnataka']):
            if company not in [x['company'] for x in issues['company_in_wrong_field']]:
                issues['company_in_wrong_field'].append({
                    'job_title': job.get('job_title', ''),
                    'company': company,
                    'location': location,
                    'url': url
                })
        
        # Check match scores distribution
        match_score = job.get('match_score', 0)
        if match_score:
            score_str = f"{match_score:.3f}"
            issues['same_match_scores'][score_str] = issues['same_match_scores'].get(score_str, 0) + 1
        
        # Check missing descriptions
        if not job.get('description') or job.get('description', '').strip() == '':
            issues['missing_descriptions'] += 1
    
    # Find most common match scores
    top_match_scores = sorted(issues['same_match_scores'].items(), key=lambda x: x[1], reverse=True)[:10]
    
    conn.close()
    
    return issues, top_match_scores

def print_analysis(issues, top_match_scores):
    """Print analysis results"""
    print("\n" + "="*80)
    print("DATA QUALITY ANALYSIS")
    print("="*80)
    
    print(f"\nTotal Jobs: {issues['total_jobs']}")
    print(f"\nCritical Issues:")
    print(f"  Empty Company Names: {issues['empty_company']} ({issues['empty_company']/issues['total_jobs']*100:.1f}%)")
    print(f"  Empty URLs: {issues['empty_url']} ({issues['empty_url']/issues['total_jobs']*100:.1f}%)")
    print(f"  Duplicate URLs: {issues['duplicate_urls']}")
    print(f"  Missing Descriptions: {issues['missing_descriptions']} ({issues['missing_descriptions']/issues['total_jobs']*100:.1f}%)")
    
    if issues['non_url_urls']:
        print(f"\nNon-URL values in URL field ({len(issues['non_url_urls'])} unique):")
        for url in issues['non_url_urls'][:10]:
            print(f"  - '{url}'")
    
    if issues['company_in_wrong_field']:
        print(f"\nPossible Location in Company Field ({len(issues['company_in_wrong_field'])} cases):")
        for item in issues['company_in_wrong_field'][:10]:
            print(f"  - Company: '{item['company']}' | Location: '{item['location']}' | Title: {item['job_title']}")
    
    print(f"\nMatch Score Distribution (top 10):")
    for score, count in top_match_scores:
        print(f"  Score {score}: {count} jobs ({count/issues['total_jobs']*100:.1f}%)")
    
    print("\n" + "="*80)

if __name__ == "__main__":
    issues, top_scores = analyze_data_issues()
    print_analysis(issues, top_scores)

