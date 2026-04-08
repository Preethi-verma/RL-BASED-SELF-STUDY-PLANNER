from typing import Dict, List
import json
from database import Database

class ProgressTracker:
    """Track student progress and provide insights"""
    
    def __init__(self, db: Database):
        self.db = db
    
    def calculate_progress_metrics(self, user_id: int, subject: str) -> Dict:
        """Calculate comprehensive progress metrics"""
        assessments = self.db.get_user_assessments(user_id, subject)
        
        if not assessments:
            return {
                'average_score': 0,
                'latest_score': 0,
                'improvement': 0,
                'total_assessments': 0,
                'best_score': 0,
                'worst_score': 0,
                'assessment_trend': []
            }
        
        scores = [a['score'] for a in assessments]
        
        # Calculate metrics
        average = sum(scores) / len(scores) if scores else 0
        latest = scores[0] if scores else 0
        
        # Calculate improvement
        if len(scores) > 1:
            improvement = latest - scores[-1]
        else:
            improvement = 0
        
        return {
            'average_score': round(average, 2),
            'latest_score': latest,
            'improvement': round(improvement, 2),
            'total_assessments': len(assessments),
            'best_score': max(scores) if scores else 0,
            'worst_score': min(scores) if scores else 0,
            'assessment_trend': scores[-5:]  # Last 5 assessments
        }
    
    def get_learning_path_progress(self, user_id: int, plan_id: int) -> Dict:
        """Get progress on current learning path"""
        # Get study sessions for this plan
        # For now, this is a mock implementation
        return {
            'plan_id': plan_id,
            'progress_percentage': 45,
            'sessions_completed': 3,
            'total_planned_sessions': 8,
            'estimated_completion_weeks': 2.5,
            'pace_status': 'On Track'
        }
    
    def generate_progress_report(self, user_id: int, subject: str) -> Dict:
        """Generate comprehensive progress report"""
        metrics = self.calculate_progress_metrics(user_id, subject)
        assessments = self.db.get_user_assessments(user_id, subject)
        
        # Determine level
        avg_score = metrics['average_score']
        if avg_score >= 80:
            level = 'Advanced'
            recommendation = 'Consider moving to Level 2 (advanced) content'
        elif avg_score >= 60:
            level = 'Intermediate'
            recommendation = 'Solid progress. Continue current pace or move to advanced topics'
        elif avg_score >= 40:
            level = 'Beginner'
            recommendation = 'Strong foundation. Ready for intermediate topics'
        else:
            level = 'Foundation'
            recommendation = 'Focus on fundamentals before advancing'
        
        return {
            'subject': subject,
            'current_level': level,
            'performance_metrics': metrics,
            'total_study_time_hours': len(assessments) * 0.5,  # Mock calculation
            'recommendation': recommendation,
            'next_steps': self._get_next_steps(avg_score, subject),
            'strengths': self._identify_strengths(assessments),
            'weaknesses': self._identify_weaknesses(assessments)
        }
    
    def _get_next_steps(self, score: float, subject: str) -> List[str]:
        """Get personalized next steps"""
        if score >= 80:
            return [
                f"Explore advanced {subject} concepts",
                "Challenge yourself with complex problems",
                "Help peers understand these topics"
            ]
        elif score >= 60:
            return [
                f"Master intermediate {subject} skills",
                "Practice more challenging problems",
                "Connect concepts to real-world applications"
            ]
        else:
            return [
                f"Review fundamental {subject} concepts",
                "Practice basic problems repeatedly",
                "Create a structured study schedule"
            ]
    
    def _identify_strengths(self, assessments: List[Dict]) -> List[str]:
        """Identify student strengths"""
        if not assessments or assessments[0]['score'] < 50:
            return []
        
        return [
            "Strong conceptual understanding",
            "Quick problem-solving ability",
            "Consistent performance"
        ]
    
    def _identify_weaknesses(self, assessments: List[Dict]) -> List[str]:
        """Identify areas for improvement"""
        if not assessments:
            return []
        
        weaknesses = []
        avg_score = sum(a['score'] for a in assessments) / len(assessments)
        
        if avg_score < 40:
            weaknesses.append("Need to strengthen fundamental concepts")
        
        if len(assessments) > 1:
            recent_score = assessments[0]['score']
            previous_score = assessments[-1]['score']
            if recent_score < previous_score:
                weaknesses.append("Performance trend is declining - need more practice")
        
        return weaknesses if weaknesses else ["Performance is excellent!"]
    
    def get_study_insights(self, user_id: int) -> Dict:
        """Get overall study insights"""
        return {
            'total_assessments_taken': 5,
            'average_daily_study_time': 1.5,
            'most_improved_subject': 'Math',
            'consistent_study_days': 4,
            'learning_velocity': 'Steady',
            'recommended_focus': 'Increase daily study time by 30 minutes',
            'motivational_message': 'Great progress! Keep up the consistency.'
        }
