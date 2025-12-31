"""
Export matched jobs to CSV format for easy viewing in Excel
"""
import sqlite3
import csv
from datetime import datetime

def export_matched_jobs_to_csv(db_path: str = "./logs/applications.db", 
                                min_match_score: float = 0.0,
                                output_file: str = None):
    """Export matched jobs to CSV"""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    # Get all matched jobs
    cursor.execute("""
        SELECT 
            job_title, company, job_url, location, source, status,
            match_score, score, reasoning, description, requirements,
            skills, experience, salary, job_type, timestamp,
            discovered_date, posted_date
        FROM applications 
        WHERE match_score >= ?
        ORDER BY match_score DESC, score DESC
    """, (min_match_score,))
    
    jobs = [dict(row) for row in cursor.fetchall()]
    conn.close()
    
    if output_file is None:
        output_file = f"matched_jobs_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    
    # Write to CSV
    if jobs:
        fieldnames = [
            'job_title', 'company', 'location', 'job_url', 'source', 'status',
            'match_score', 'score', 'skills', 'experience', 'salary', 
            'job_type', 'posted_date', 'discovered_date', 'timestamp',
            'reasoning', 'description', 'requirements'
        ]
        
        with open(output_file, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames, extrasaction='ignore')
            writer.writeheader()
            
            for job in jobs:
                # Clean up the data for CSV
                row = {}
                for field in fieldnames:
                    value = job.get(field, '')
                    # Convert None to empty string
                    if value is None:
                        value = ''
                    # Truncate very long text fields
                    if field in ['description', 'requirements', 'reasoning'] and len(str(value)) > 5000:
                        value = str(value)[:5000] + '...'
                    row[field] = value
                writer.writerow(row)
    
    return output_file, len(jobs)

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Export matched jobs to CSV')
    parser.add_argument('--db', default='./logs/applications.db', help='Database path')
    parser.add_argument('--min-score', type=float, default=0.0, help='Minimum match score threshold')
    parser.add_argument('--output', type=str, help='Output CSV file name')
    
    args = parser.parse_args()
    
    filename, count = export_matched_jobs_to_csv(args.db, args.min_score, args.output)
    print(f"\n✅ Exported {count} matched jobs to: {filename}\n")

