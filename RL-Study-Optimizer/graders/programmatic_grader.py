import numpy as np
from typing import Dict

class ProgrammaticGrader:
    """
    Objective programmatic grader scoring 0.0-1.0
    """
    
    def __init__(self):
        self.name = "ProgrammaticGrader"
    
    def grade_consistency(self, days_studied: int, total_days: int) -> float:
        """Consistency Score (0.0-1.0)"""
        if total_days == 0:
            return 0.0
        
        score = days_studied / total_days
        return max(0.0, min(1.0, float(score)))
    
    def grade_efficiency(self, retention_gained: float, hours_spent: float) -> float:
        """Efficiency Score (0.0-1.0)"""
        if hours_spent == 0:
            return 0.0
        
        efficiency = retention_gained / hours_spent
        normalized = min(1.0, efficiency / 0.5)
        return max(0.0, min(1.0, float(normalized)))
    
    def grade_fatigue_management(self, avg_fatigue: float) -> float:
        """Fatigue Management Score (0.0-1.0)"""
        return max(0.0, float(1.0 - avg_fatigue))
    
    def grade_retention(self, retention_score: float) -> float:
        """Retention Score (already 0.0-1.0)"""
        return max(0.0, min(1.0, float(retention_score)))
    
    def compute_composite_score(self,
                               consistency: float,
                               efficiency: float,
                               fatigue_mgmt: float,
                               retention: float) -> float:
        """Final programmatic score (0.0-1.0)"""
        score = (
            0.30 * consistency +
            0.25 * efficiency +
            0.20 * fatigue_mgmt +
            0.25 * retention
        )
        return max(0.0, min(1.0, float(score)))
    
    def grade_detailed(self, metrics: Dict) -> Dict[str, float]:
        """Comprehensive grading"""
        
        days_studied = metrics.get("days_studied", 1)
        total_days = metrics.get("total_days", 1)
        retention = metrics.get("retention", 0.5)
        hours_spent = metrics.get("hours_spent", 1.0)
        avg_fatigue = metrics.get("avg_fatigue", 0.5)
        
        consistency_score = self.grade_consistency(days_studied, total_days)
        efficiency_score = self.grade_efficiency(retention, hours_spent)
        fatigue_score = self.grade_fatigue_management(avg_fatigue)
        retention_score = self.grade_retention(retention)
        
        composite = self.compute_composite_score(
            consistency_score,
            efficiency_score,
            fatigue_score,
            retention_score
        )
        
        return {
            "consistency": consistency_score,
            "efficiency": efficiency_score,
            "fatigue_management": fatigue_score,
            "retention": retention_score,
            "composite": composite,
            "pass": composite >= 0.60
        }
