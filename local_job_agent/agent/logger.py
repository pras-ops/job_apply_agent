"""
Logger - Local logging system for applications
"""
import json
import sqlite3
import os
from datetime import datetime
from typing import Dict, Any, List, Optional
from pathlib import Path


class ApplicationLogger:
    """
    Logs application attempts locally (JSON or SQLite)
    """
    
    def __init__(self, log_format: str = "json", database_path: Optional[str] = None):
        """
        Initialize logger
        
        Args:
            log_format: "json" or "sqlite"
            database_path: Path to SQLite database (if format is sqlite)
        """
        self.log_format = log_format
        self.database_path = database_path or "./logs/applications.db"
        
        # Create logs directory if needed
        if self.log_format == "sqlite":
            os.makedirs(os.path.dirname(self.database_path), exist_ok=True)
            self._init_database()
        else:
            os.makedirs("./logs", exist_ok=True)
    
    def _init_database(self):
        """Initialize SQLite database with enhanced schema"""
        conn = sqlite3.connect(self.database_path)
        cursor = conn.cursor()
        
        # Create table with enhanced schema
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS applications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                
                -- Basic Job Info
                job_title TEXT NOT NULL,
                company TEXT NOT NULL,
                job_url TEXT UNIQUE NOT NULL,  -- Prevent duplicates
                location TEXT,
                source TEXT,  -- career_page, linkedin, naukri, ats
                
                -- Status & Scoring
                status TEXT NOT NULL,  -- discovered, submitted, skipped, failed
                match_score REAL,  -- 0-1 scale
                score INTEGER,  -- 0-100 scale
                reasoning TEXT,  -- Why this score
                
                -- Job Details
                description TEXT,
                requirements TEXT,
                skills TEXT,  -- Comma-separated
                experience TEXT,
                salary TEXT,
                job_type TEXT,  -- Full-time, Part-time, etc.
                
                -- Timestamps
                timestamp TEXT NOT NULL,
                discovered_date TEXT,
                posted_date TEXT,
                
                -- Additional Data (JSON for flexibility)
                application_data TEXT,
                
                -- Metadata
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Create indexes for faster queries
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_job_url ON applications(job_url)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_status ON applications(status)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_timestamp ON applications(timestamp)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_company ON applications(company)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_source ON applications(source)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_score ON applications(score)")
        
        conn.commit()
        conn.close()
    
    def log_application(self, application_data: Dict[str, Any]):
        """
        Log an application attempt
        
        Args:
            application_data: Dictionary with application information
        """
        if self.log_format == "sqlite":
            self._log_to_sqlite(application_data)
        else:
            self._log_to_json(application_data)
    
    def _log_to_sqlite(self, data: Dict[str, Any]):
        """Log to SQLite database with enhanced fields"""
        try:
            conn = sqlite3.connect(self.database_path)
            cursor = conn.cursor()
            
            # Extract nested data
            app_data = data.get("application_data", {})
            if isinstance(app_data, str):
                 try:
                     app_data = json.loads(app_data)
                 except:
                     app_data = {}
            
            # Helper to get list as string
            skills = app_data.get("skills", [])
            if isinstance(skills, list):
                skills_str = ", ".join(skills)
            else:
                skills_str = str(skills)
            
            cursor.execute("""
                INSERT OR IGNORE INTO applications 
                (job_title, company, job_url, location, source, status, 
                 match_score, score, reasoning, description, requirements,
                 skills, experience, salary, job_type, timestamp, 
                 discovered_date, posted_date, application_data)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                data.get("job_title", ""),
                data.get("company", ""),
                data.get("job_url", ""),
                app_data.get("location", ""),
                app_data.get("source", "career_page"),
                data.get("status", "discovered"),
                data.get("match_score", 0.0),
                data.get("score", 0),  # 0-100 score
                data.get("reasoning", ""),
                str(app_data.get("description", ""))[:1000],  # Truncate long descriptions
                str(app_data.get("requirements", "")),
                skills_str,
                str(app_data.get("experience", "")),
                str(app_data.get("salary", "")),
                str(app_data.get("job_type", "")),
                data.get("timestamp", datetime.now().isoformat()),
                data.get("discovered_date", datetime.now().isoformat()),
                app_data.get("posted_date", ""),
                json.dumps(data)  # Full data as backup
            ))
            
            conn.commit()
            conn.close()
        except Exception as e:
            print(f"   ⚠️  Error logging to SQLite: {e}")
    
    def _log_to_json(self, data: Dict[str, Any]):
        """Log to JSON file"""
        log_file = f"./logs/applications_{datetime.now().strftime('%Y-%m-%d')}.json"
        
        # Load existing logs
        applications = []
        if os.path.exists(log_file):
            with open(log_file, 'r') as f:
                try:
                    applications = json.load(f)
                except:
                    applications = []
        
        # Add new application
        applications.append(data)
        
        # Write back
        with open(log_file, 'w') as f:
            json.dump(applications, f, indent=2)
    
    def get_applications_today(self) -> List[Dict[str, Any]]:
        """Get all applications logged today"""
        today = datetime.now().strftime('%Y-%m-%d')
        return self.get_applications_by_date(today)

    def get_applications_by_date(self, date_str: str) -> List[Dict[str, Any]]:
        """Get applications for a specific date (YYYY-MM-DD)"""
        if self.log_format == "sqlite":
            conn = sqlite3.connect(self.database_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute("""
                SELECT * FROM applications 
                WHERE date(timestamp) = date(?)
            """, (date_str,))
            
            rows = cursor.fetchall()
            applications = [dict(row) for row in rows]
            conn.close()
            return applications
        else:
            log_file = f"./logs/applications_{date_str}.json"
            if os.path.exists(log_file):
                with open(log_file, 'r') as f:
                    return json.load(f)
            return []
    
    def get_application_count_today(self, only_submitted: bool = True) -> int:
        """Get count of applications today"""
        applications = self.get_applications_today()
        if only_submitted:
            return len([app for app in applications if app.get("status") == "submitted"])
        return len(applications)
    
    def get_all_applications(self) -> List[Dict[str, Any]]:
        """Get all logged applications"""
        if self.log_format == "sqlite":
            conn = sqlite3.connect(self.database_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM applications ORDER BY timestamp DESC")
            
            rows = cursor.fetchall()
            applications = [dict(row) for row in rows]
            conn.close()
            return applications
        else:
            # Load all JSON files
            all_applications = []
            logs_dir = Path("./logs")
            for log_file in logs_dir.glob("applications_*.json"):
                with open(log_file, 'r') as f:
                    try:
                        applications = json.load(f)
                        all_applications.extend(applications)
                    except:
                        continue
            return all_applications

    # Analytics Methods
    
    def get_jobs_by_score(self, min_score: int = 70) -> List[Dict[str, Any]]:
        """Get jobs with score >= min_score"""
        if self.log_format != "sqlite":
            return []
            
        conn = sqlite3.connect(self.database_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("""
            SELECT * FROM applications 
            WHERE score >= ? 
            ORDER BY score DESC
        """, (min_score,))
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]

    def get_statistics(self) -> Dict[str, Any]:
        """Get comprehensive statistics"""
        if self.log_format != "sqlite":
            return {}
            
        conn = sqlite3.connect(self.database_path)
        cursor = conn.cursor()
        
        stats = {}
        
        # Total jobs
        cursor.execute("SELECT COUNT(*) FROM applications")
        stats["total_jobs"] = cursor.fetchone()[0]
        
        # By status
        cursor.execute("SELECT status, COUNT(*) FROM applications GROUP BY status")
        stats["by_status"] = dict(cursor.fetchall())
        
        # By source
        cursor.execute("SELECT source, COUNT(*) FROM applications GROUP BY source")
        stats["by_source"] = dict(cursor.fetchall())
        
        # Average scores
        cursor.execute("SELECT AVG(score) FROM applications WHERE score > 0")
        result = cursor.fetchone()[0]
        stats["avg_score"] = round(result, 1) if result else 0
        
        # Top companies
        cursor.execute("""
            SELECT company, COUNT(*) as count 
            FROM applications 
            GROUP BY company 
            ORDER BY count DESC 
            LIMIT 10
        """)
        stats["top_companies"] = list(cursor.fetchall())
        
        conn.close()
        return stats

