"""
Excel Exporter - Exports discovered jobs to Excel file
"""
from typing import List, Dict, Any
from datetime import datetime
import os


class ExcelExporter:
    """
    Exports job data to Excel file with all details
    """
    
    def __init__(self, output_dir: str = "./exports"):
        """
        Initialize Excel exporter
        
        Args:
            output_dir: Directory to save Excel files
        """
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
    
    def export_jobs_to_excel(self, jobs: List[Dict[str, Any]], filename: str = None) -> str:
        """
        Export jobs to Excel file
        
        Args:
            jobs: List of job dictionaries
            filename: Optional custom filename (default: jobs_YYYY-MM-DD_HH-MM-SS.xlsx)
        
        Returns:
            Path to exported Excel file
        """
        try:
            import pandas as pd
        except ImportError:
            # Fallback to openpyxl if pandas not available
            return self._export_with_openpyxl(jobs, filename)
        
        if not filename:
            timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
            filename = f"jobs_{timestamp}.xlsx"
        
        if not filename.endswith('.xlsx'):
            filename += '.xlsx'
        
        filepath = os.path.join(self.output_dir, filename)
        
        # Prepare data for Excel
        excel_data = []
        for job in jobs:
            row = {
                "Job Title": job.get("title", ""),
                "Company": job.get("company", ""),
                "Location": job.get("location", ""),
                "Job URL": job.get("url", ""),
                "Match Score": job.get("match_score", 0.0),
                "Description": job.get("description", "")[:500] if job.get("description") else "",  # Limit description
                "Requirements": job.get("requirements", ""),
                "Skills": ", ".join(job.get("skills", [])) if isinstance(job.get("skills"), list) else str(job.get("skills", "")),
                "Experience": job.get("experience", ""),
                "Salary": job.get("salary", ""),
                "Job Type": job.get("job_type", ""),
                "Posted Date": job.get("posted_date", ""),
                "Source": job.get("source", "career_page"),  # career_page, linkedin, naukri
                "Discovered Date": job.get("timestamp", datetime.now().isoformat()),
                "Status": job.get("status", "discovered")
            }
            excel_data.append(row)
        
        # Create DataFrame
        df = pd.DataFrame(excel_data)
        
        # Export to Excel with formatting
        with pd.ExcelWriter(filepath, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name='Discovered Jobs', index=False)
            
            # Get workbook and worksheet for formatting
            workbook = writer.book
            worksheet = writer.sheets['Discovered Jobs']
            
            # Auto-adjust column widths
            for column in worksheet.columns:
                max_length = 0
                column_letter = column[0].column_letter
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                adjusted_width = min(max_length + 2, 50)  # Max width 50
                worksheet.column_dimensions[column_letter].width = adjusted_width
            
            # Freeze header row
            worksheet.freeze_panes = 'A2'
            
            # Make header row bold
            from openpyxl.styles import Font
            for cell in worksheet[1]:
                cell.font = Font(bold=True)
        
        return filepath
    
    def _export_with_openpyxl(self, jobs: List[Dict[str, Any]], filename: str = None) -> str:
        """Fallback export using openpyxl directly"""
        try:
            from openpyxl import Workbook
            from openpyxl.styles import Font
        except ImportError:
            raise ImportError("Please install pandas or openpyxl: pip install pandas openpyxl")
        
        if not filename:
            timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-SS")
            filename = f"jobs_{timestamp}.xlsx"
        
        if not filename.endswith('.xlsx'):
            filename += '.xlsx'
        
        filepath = os.path.join(self.output_dir, filename)
        
        # Create workbook
        wb = Workbook()
        ws = wb.active
        ws.title = "Discovered Jobs"
        
        # Headers
        headers = [
            "Job Title", "Company", "Location", "Job URL", "Match Score",
            "Description", "Requirements", "Skills", "Experience", "Salary",
            "Job Type", "Posted Date", "Source", "Discovered Date", "Status"
        ]
        ws.append(headers)
        
        # Make headers bold
        for cell in ws[1]:
            cell.font = Font(bold=True)
        
        # Add data rows
        for job in jobs:
            row = [
                job.get("title", ""),
                job.get("company", ""),
                job.get("location", ""),
                job.get("url", ""),
                job.get("match_score", 0.0),
                job.get("description", "")[:500] if job.get("description") else "",
                job.get("requirements", ""),
                ", ".join(job.get("skills", [])) if isinstance(job.get("skills"), list) else str(job.get("skills", "")),
                job.get("experience", ""),
                job.get("salary", ""),
                job.get("job_type", ""),
                job.get("posted_date", ""),
                job.get("source", "career_page"),
                job.get("timestamp", datetime.now().isoformat()),
                job.get("status", "discovered")
            ]
            ws.append(row)
        
        # Auto-adjust column widths
        for column in ws.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                try:
                    if cell.value and len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = min(max_length + 2, 50)
            ws.column_dimensions[column_letter].width = adjusted_width
        
        # Freeze header row
        ws.freeze_panes = 'A2'
        
        # Save
        wb.save(filepath)
        return filepath

