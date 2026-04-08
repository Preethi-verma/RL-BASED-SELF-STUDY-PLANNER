from typing import Dict, List
from database import Database

class FeedbackSystem:
    """Provide continuous feedback and improvement suggestions"""
    
    def __init__(self, db: Database):
        self.db = db
    
    def generate_assessment_feedback(self, user_id: int, assessment_id: int,
                                    score: float, subject: str) -> Dict:
        """Generate detailed feedback after assessment"""
        
        # Check if feedback already exists
        existing_feedback = self.db.get_feedback(user_id, assessment_id)
        if existing_feedback:
            return existing_feedback
        
        feedback_text = self._generate_feedback_text(score)
        recommendations = self._generate_recommendations(score, subject)
        
        # Save feedback
        self.db.save_feedback(user_id, assessment_id, feedback_text, recommendations)
        
        return {
            'feedback': feedback_text,
            'recommendations': recommendations
        }
    
    def _generate_feedback_text(self, score: float) -> str:
        """Generate personalized feedback based on score"""
        if score >= 90:
            return """Exceptional performance! You've demonstrated outstanding mastery of this material. 
Your understanding is comprehensive and your problem-solving approach is excellent. This is the level of 
understanding that will serve you well in advanced coursework and real-world applications."""
        elif score >= 80:
            return """Excellent work! You've shown strong understanding of the core concepts. Your answers 
demonstrate solid reasoning and good grasp of the material. With a bit more practice on edge cases, 
you'll be ready for more advanced topics."""
        elif score >= 70:
            return """Good job! You've demonstrated a solid understanding of most concepts. Your fundamental 
knowledge is strong, but there are a few areas where deeper understanding would help. Keep practicing 
these concepts and you'll continue to improve."""
        elif score >= 60:
            return """You're making progress! You've grasped the basic concepts, and your effort is evident. 
However, there are several areas that need more attention and practice. Focus on understanding the 
fundamentals more deeply before moving to more complex topics."""
        elif score >= 40:
            return """You're on the right track, but significant gaps remain. The foundation you're building 
is important, but you need more focused practice. Don't get discouraged - consistency and targeted study 
will help you improve rapidly."""
        else:
            return """This is just the beginning of your learning journey. You've identified the areas that 
need the most attention, which is valuable insight. Create a structured study plan, work with available 
resources, and don't hesitate to seek help. Improvement will come with dedicated effort."""
    
    def _generate_recommendations(self, score: float, subject: str) -> str:
        """Generate specific recommendations based on performance"""
        recommendations = ""
        
        if score >= 80:
            recommendations = f"""Immediate Actions:
1. Explore advanced {subject} concepts beyond the current curriculum
2. Attempt challenging problems that combine multiple concepts
3. Teach others - explaining concepts reinforces your understanding

Study Approach:
• Shift from memorization to deep conceptual understanding
• Connect concepts to real-world applications
• Try teaching the material to someone else

Resources:
• Look for advanced textbooks or online courses in {subject}
• Participate in problem-solving competitions
• Work on projects that apply {subject} concepts"""
        
        elif score >= 60:
            recommendations = f"""Immediate Actions:
1. Review the concepts you struggled with in this assessment
2. Complete additional practice problems on weak areas
3. Create a summary of key concepts for reference

Study Approach:
• Space out your study sessions (distributed practice)
• Use active recall - test yourself frequently
• Work through problems step-by-step

Resources:
• Review course materials or textbooks again
• Find online videos explaining difficult concepts
• Practice with worked examples"""
        
        elif score >= 40:
            recommendations = f"""Immediate Actions:
1. Identify the specific topics where you struggled
2. Go back to the basics and review foundational concepts
3. Create a structured 2-week study plan

Study Approach:
• Study one concept at a time thoroughly
• Use the Pomodoro technique (25 min study, 5 min break)
• Always start with simple examples before complex ones

Resources:
• Use beginner-friendly tutorials and videos
• Work with a study partner or tutor
• Try interactive online learning platforms
• Write notes in your own words"""
        
        else:
            recommendations = f"""Critical Actions Needed:
1. Assess your current understanding of {subject} fundamentals
2. Create a intensive study plan with clear daily goals
3. Establish a consistent study routine

Study Approach:
• Dedicate 2-3 hours daily to focused study
• Break material into smaller chunks
• Combine multiple learning methods (reading, videos, practice)
• Track your daily progress

Resources:
• Start with introductory-level content
• Use interactive platforms with step-by-step guidance
• Seek immediate help from instructors or tutors
• Join study groups for peer support

Motivation:
Remember: Everyone starts somewhere. Consistent effort over time leads to dramatic improvement. 
Track your progress weekly - you'll be surprised how much you improve with dedicated effort."""
        
        return recommendations
    
    def get_adaptive_suggestions(self, user_id: int, subject: str,
                               recent_scores: List[float]) -> Dict:
        """Get adaptive suggestions based on learning patterns"""
        
        if not recent_scores:
            return {}
        
        avg_recent = sum(recent_scores) / len(recent_scores)
        trend = "improving" if recent_scores[0] > recent_scores[-1] else "declining" if recent_scores[0] < recent_scores[-1] else "stable"
        
        suggestions = {
            'current_status': f"Your recent average is {avg_recent:.1f}% with a {trend} trend",
            'personalized_tips': self._get_learning_tips(avg_recent, trend),
            'study_schedule_suggestion': self._get_schedule_suggestion(avg_recent),
            'resources': self._get_recommended_resources(subject, avg_recent)
        }
        
        return suggestions
    
    def _get_learning_tips(self, score: float, trend: str) -> List[str]:
        """Get learning tips based on performance"""
        tips = []
        
        if trend == "declining":
            tips.append("Your performance is declining. Take a step back and review fundamentals.")
            tips.append("Consider reducing study load and revisiting previous topics.")
        elif trend == "improving":
            tips.append("Great trend! Your effort is paying off. Keep up the momentum.")
            tips.append("Consider gradually increasing difficulty as you improve.")
        
        if score < 50:
            tips.extend([
                "Practice basic examples repeatedly until they become intuitive",
                "Use visual aids and diagrams to understand concepts",
                "Study with a peer or tutor for guidance"
            ])
        elif score < 70:
            tips.extend([
                "Test yourself frequently with practice problems",
                "Explain concepts out loud to someone else",
                "Connect new concepts to things you already understand"
            ])
        else:
            tips.extend([
                "Challenge yourself with complex, multi-step problems",
                "Try to derive formulas or proofs from first principles",
                "Teach others what you've learned"
            ])
        
        return tips
    
    def _get_schedule_suggestion(self, score: float) -> str:
        """Get study schedule suggestion"""
        if score < 40:
            return "Study the material daily: 45-50 min focused study + 10 min break, repeat 3-4 times per session"
        elif score < 60:
            return "Study 4-5 days per week: 50 min study + 10 min break, do 2-3 cycles per session"
        elif score < 80:
            return "Study 3-4 days per week: 60 min focused study + 10 min break, do 2 cycles per session"
        else:
            return "Study 2-3 days per week: 90 min deep learning sessions with 15 min breaks"
    
    def _get_recommended_resources(self, subject: str, score: float) -> Dict:
        """Get recommended resources based on performance level"""
        
        resource_map = {
            "Math": {
                "beginner": ["Khan Academy (Math)", "3Blue1Brown YouTube", "Paul's Online Math Notes"],
                "intermediate": ["Art of Problem Solving", "NIST Digital Library", "Brilliant.org"],
                "advanced": ["Wolfram MathWorld", "Research Papers", "Advanced Textbooks"]
            },
            "Physics": {
                "beginner": ["Khan Academy (Physics)", "OpenStax Physics", "7 min Physics YouTube"],
                "intermediate": ["MIT OCW Physics", "Physics Classroom", "Hyperphysics"],
                "advanced": ["Physics Stack Exchange", "ArXiv Papers", "University Lectures"]
            },
            "Chemistry": {
                "beginner": ["Khan Academy (Chemistry)", "OpenStax Chemistry", "Amoeba Sisters"],
                "intermediate": ["LibreTexts Chemistry", "NIST Chemistry WebBook", "ChemGuide"],
                "advanced": ["Nature Chemistry", "Chemical Reviews", "University Textbooks"]
            },
            "Biology": {
                "beginner": ["Khan Academy (Biology)", "OpenStax Biology", "Amoeba Sisters"],
                "intermediate": ["OpenStax Anatomy", "NCBI Resources", "Campbell Biology"],
                "advanced": ["Nature Biology", "Cell Journal", "Research Papers"]
            },
            "Programming": {
                "beginner": ["Codecademy", "FreeCodeCamp", "Python.org Tutorials"],
                "intermediate": ["LeetCode", "HackerRank", "Udacity"],
                "advanced": ["GitHub", "System Design Interview", "Research Papers"]
            }
        }
        
        if score < 50:
            level = "beginner"
        elif score < 75:
            level = "intermediate"
        else:
            level = "advanced"
        
        resources = resource_map.get(subject, {}).get(level, [])
        
        return {
            'level': level.capitalize(),
            'recommended_resources': resources,
            'learning_approach': self._get_learning_approach(level)
        }
    
    def _get_learning_approach(self, level: str) -> str:
        """Get recommended learning approach"""
        approaches = {
            'beginner': 'Start with foundational content. Watch videos, read simple explanations. Do easy practice problems with solutions available.',
            'intermediate': 'Work on moderately difficult problems. Read detailed explanations. Start applying concepts to real situations.',
            'advanced': 'Tackle complex, multi-concept problems. Read research papers and advanced materials. Create your own projects and solutions.'
        }
        return approaches.get(level, '')
