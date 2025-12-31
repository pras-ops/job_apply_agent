"""
Get all matched jobs with complete details
Run from project root: python scripts/export/get_all_matched_jobs_details.py
"""
import sqlite3
import json
import sys
from datetime import datetime
from pathlib import Path

# Add parent directories to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

def get_all_matched_jobs(db_path: str = "./logs/applications.db", min_match_score: float = 0.0):
    """Get all matched jobs with full details"""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    # Get all matched jobs with full details
    cursor.execute("""
        SELECT 
            id, job_title, company, job_url, location, source, status,
            match_score, score, reasoning, description, requirements,
            skills, experience, salary, job_type, timestamp,
            discovered_date, posted_date
        FROM applications 
        WHERE match_score >= ?
        ORDER BY match_score DESC, score DESC
    """, (min_match_score,))
    
    jobs = []
    for row in cursor.fetchall():
        job_dict = dict(row)
        jobs.append(job_dict)
    
    conn.close()
    return jobs

def print_all_jobs_details(jobs: list):
    """Print all jobs with complete details"""
    print("\n" + "="*80)
    print(f"📊 ALL MATCHED JOBS DETAILS ({len(jobs)} jobs)")
    print("="*80)
    
    for idx, job in enumerate(jobs, 1):
        print(f"\n{'='*80}")
        print(f"JOB #{idx}")
        print(f"{'='*80}")
        
        # Basic Info
        print(f"\n📌 Basic Information:")
        print(f"   Job Title: {job.get('job_title', 'N/A')}")
        print(f"   Company: {job.get('company', 'N/A')}")
        print(f"   Location: {job.get('location', 'N/A')}")
        print(f"   Job URL: {job.get('job_url', 'N/A')}")
        print(f"   Source: {job.get('source', 'N/A')}")
        print(f"   Status: {job.get('status', 'N/A')}")
        
        # Scoring
        print(f"\n📊 Scoring:")
        match_score = job.get('match_score', 0)
        score = job.get('score', 0)
        print(f"   Match Score: {match_score:.3f} (0.0 - 1.0)")
        print(f"   Overall Score: {score}/100")
        
        # Reasoning
        if job.get('reasoning'):
            reasoning = job.get('reasoning', '')
            print(f"\n💭 Reasoning:")
            # Print reasoning with word wrap
            words = reasoning.split()
            line = "   "
            for word in words:
                if len(line + word) > 76:
                    print(line)
                    line = "   " + word + " "
                else:
                    line += word + " "
            if line.strip():
                print(line)
        
        # Job Details
        if job.get('description'):
            desc = job.get('description', '')
            if len(desc) > 500:
                desc = desc[:500] + "..."
            print(f"\n📄 Description:")
            words = desc.split()
            line = "   "
            for word in words:
                if len(line + word) > 76:
                    print(line)
                    line = "   " + word + " "
                else:
                    line += word + " "
            if line.strip():
                print(line)
        
        if job.get('requirements'):
            req = job.get('requirements', '')
            print(f"\n📋 Requirements:")
            words = req.split()
            line = "   "
            for word in words:
                if len(line + word) > 76:
                    print(line)
                    line = "   " + word + " "
                else:
                    line += word + " "
            if line.strip():
                print(line)
        
        if job.get('skills'):
            print(f"\n🛠️  Skills: {job.get('skills', 'N/A')}")
        
        if job.get('experience'):
            print(f"⏱️  Experience: {job.get('experience', 'N/A')}")
        
        if job.get('salary'):
            print(f"💰 Salary: {job.get('salary', 'N/A')}")
        
        if job.get('job_type'):
            print(f"📝 Job Type: {job.get('job_type', 'N/A')}")
        
        # Dates
        if job.get('posted_date'):
            print(f"📅 Posted Date: {job.get('posted_date', 'N/A')}")
        
        if job.get('discovered_date'):
            print(f"🔍 Discovered Date: {job.get('discovered_date', 'N/A')}")
        
        if job.get('timestamp'):
            timestamp = job.get('timestamp', '')
            if timestamp:
                print(f"⏰ Timestamp: {timestamp}")
    
    print(f"\n{'='*80}")
    print(f"Total Matched Jobs: {len(jobs)}")
    print(f"{'='*80}\n")

def export_to_text_file(jobs: list, filename: str = None):
    """Export all jobs to a text file"""
    if filename is None:
        filename = f"matched_jobs_details_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
    
    with open(filename, 'w', encoding='utf-8') as f:
        f.write("="*80 + "\n")
        f.write(f"ALL MATCHED JOBS DETAILS ({len(jobs)} jobs)\n")
        f.write("="*80 + "\n\n")
        
        for idx, job in enumerate(jobs, 1):
            f.write("="*80 + "\n")
            f.write(f"JOB #{idx}\n")
            f.write("="*80 + "\n\n")
            
            f.write("Basic Information:\n")
            f.write(f"  Job Title: {job.get('job_title', 'N/A')}\n")
            f.write(f"  Company: {job.get('company', 'N/A')}\n")
            f.write(f"  Location: {job.get('location', 'N/A')}\n")
            f.write(f"  Job URL: {job.get('job_url', 'N/A')}\n")
            f.write(f"  Source: {job.get('source', 'N/A')}\n")
            f.write(f"  Status: {job.get('status', 'N/A')}\n\n")
            
            f.write("Scoring:\n")
            f.write(f"  Match Score: {job.get('match_score', 0):.3f}\n")
            f.write(f"  Overall Score: {job.get('score', 0)}/100\n\n")
            
            if job.get('reasoning'):
                f.write(f"Reasoning:\n{job.get('reasoning', '')}\n\n")
            
            if job.get('description'):
                f.write(f"Description:\n{job.get('description', '')}\n\n")
            
            if job.get('requirements'):
                f.write(f"Requirements:\n{job.get('requirements', '')}\n\n")
            
            if job.get('skills'):
                f.write(f"Skills: {job.get('skills', 'N/A')}\n")
            
            if job.get('experience'):
                f.write(f"Experience: {job.get('experience', 'N/A')}\n")
            
            if job.get('salary'):
                f.write(f"Salary: {job.get('salary', 'N/A')}\n")
            
            if job.get('job_type'):
                f.write(f"Job Type: {job.get('job_type', 'N/A')}\n")
            
            if job.get('posted_date'):
                f.write(f"Posted Date: {job.get('posted_date', 'N/A')}\n")
            
            if job.get('discovered_date'):
                f.write(f"Discovered Date: {job.get('discovered_date', 'N/A')}\n")
            
            if job.get('timestamp'):
                f.write(f"Timestamp: {job.get('timestamp', 'N/A')}\n")
            
            f.write("\n" + "="*80 + "\n\n")
        
        f.write(f"Total Matched Jobs: {len(jobs)}\n")
    
    return filename

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Get all matched jobs with complete details')
    parser.add_argument('--db', default='./logs/applications.db', help='Database path')
    parser.add_argument('--min-score', type=float, default=0.0, help='Minimum match score threshold (default: 0.0)')
    parser.add_argument('--export', action='store_true', help='Export to text file')
    parser.add_argument('--file', type=str, help='Output file name (only with --export)')
    
    args = parser.parse_args()
    
    jobs = get_all_matched_jobs(args.db, args.min_score)
    
    if args.export:
        filename = export_to_text_file(jobs, args.file)
        print(f"\n✅ Exported {len(jobs)} jobs to: {filename}\n")
    else:
        print_all_jobs_details(jobs)

