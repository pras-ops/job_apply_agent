"""
LLM Decision Tracker - Tracks LLM decisions for later analysis and rule extraction
"""
import json
import os
from datetime import datetime
from typing import Dict, Any, List
from pathlib import Path


class LLMDecisionTracker:
    """
    Tracks LLM decisions to analyze patterns and extract hard-coded rules later
    """
    
    def __init__(self, log_dir: str = "./logs/llm_decisions"):
        """
        Initialize decision tracker
        
        Args:
            log_dir: Directory to store decision logs
        """
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        self.decisions = []
        self.today_file = self.log_dir / f"decisions_{datetime.now().strftime('%Y%m%d')}.jsonl"
    
    def log_decision(self, decision_type: str, input_data: Dict[str, Any], 
                     llm_output: Dict[str, Any], final_decision: Any, 
                     context: Dict[str, Any] = None):
        """
        Log an LLM decision for later analysis
        
        Args:
            decision_type: Type of decision (e.g., "keyword_match", "job_listing_link", "url_filter")
            input_data: Input data to LLM
            llm_output: Raw LLM output
            final_decision: Final decision made (True/False, URL, etc.)
            context: Additional context (URL, page content preview, etc.)
        """
        decision_record = {
            "timestamp": datetime.now().isoformat(),
            "decision_type": decision_type,
            "input": input_data,
            "llm_output": llm_output,
            "final_decision": final_decision,
            "context": context or {}
        }
        
        self.decisions.append(decision_record)
        
        # Append to daily log file (JSONL format)
        try:
            with open(self.today_file, 'a', encoding='utf-8') as f:
                f.write(json.dumps(decision_record) + '\n')
        except Exception as e:
            print(f"Error logging decision: {e}")
    
    def get_statistics(self, decision_type: str = None) -> Dict[str, Any]:
        """
        Get statistics about decisions (for analysis)
        
        Args:
            decision_type: Filter by decision type (optional)
            
        Returns:
            Statistics dictionary
        """
        decisions = self.decisions
        if decision_type:
            decisions = [d for d in decisions if d["decision_type"] == decision_type]
        
        if not decisions:
            return {"total": 0}
        
        # Count decisions
        total = len(decisions)
        true_count = sum(1 for d in decisions if d["final_decision"] is True)
        false_count = sum(1 for d in decisions if d["final_decision"] is False)
        
        # Extract patterns
        patterns = {}
        for decision in decisions:
            decision_type_key = decision["decision_type"]
            if decision_type_key not in patterns:
                patterns[decision_type_key] = {"true": 0, "false": 0, "examples": []}
            
            if decision["final_decision"] is True:
                patterns[decision_type_key]["true"] += 1
            else:
                patterns[decision_type_key]["false"] += 1
            
            # Store examples (limit to 10 per type)
            if len(patterns[decision_type_key]["examples"]) < 10:
                patterns[decision_type_key]["examples"].append({
                    "input": decision["input"],
                    "decision": decision["final_decision"]
                })
        
        return {
            "total": total,
            "true_count": true_count,
            "false_count": false_count,
            "true_percentage": (true_count / total * 100) if total > 0 else 0,
            "patterns": patterns
        }
    
    def export_for_analysis(self, output_file: str = None) -> str:
        """
        Export decisions to a file for analysis
        
        Args:
            output_file: Output file path (optional)
            
        Returns:
            Path to exported file
        """
        if not output_file:
            output_file = self.log_dir / f"analysis_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        export_data = {
            "export_date": datetime.now().isoformat(),
            "total_decisions": len(self.decisions),
            "statistics": self.get_statistics(),
            "decisions": self.decisions
        }
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(export_data, f, indent=2, ensure_ascii=False)
        
        return str(output_file)

