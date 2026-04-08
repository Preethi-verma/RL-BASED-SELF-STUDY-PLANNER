from typing import Dict

class CompositeGrader:
    """
    Final evaluation combining RL + Programmatic + LLM
    Final Score = 50% RL + 30% Programmatic + 20% LLM
    """
    
    def __init__(self):
        self.weights = {
            "rl_reward": 0.50,
            "programmatic": 0.30,
            "llm": 0.20
        }
    
    def grade_final(self,
                   rl_rewards: float,
                   programmatic_score: float,
                   llm_score: float) -> Dict:
        """
        Composite scoring (0-100 scale for judges)
        """
        
        # Normalize all to 0-10 scale
        rl_normalized = min(10.0, (rl_rewards / 100.0) * 10.0)
        prog_normalized = programmatic_score * 10.0
        llm_normalized = llm_score
        
        # Weighted sum
        final_score = (
            self.weights["rl_reward"] * rl_normalized +
            self.weights["programmatic"] * prog_normalized +
            self.weights["llm"] * llm_normalized
        )
        
        # Determine pass/fail
        passes = final_score >= 6.0
        
        return {
            "rl_component": float(rl_normalized),
            "programmatic_component": float(prog_normalized),
            "llm_component": float(llm_normalized),
            "final_score": float(min(10.0, max(0.0, final_score))),
            "percentage": float(min(100, max(0, (final_score / 10.0) * 100))),
            "status": "PASS" if passes else "FAIL",
            "grade": self._get_grade(final_score)
        }
    
    def _get_grade(self, score: float) -> str:
        """Convert score to letter grade"""
        if score >= 9.0:
            return "A+ (Excellent)"
        elif score >= 8.0:
            return "A (Very Good)"
        elif score >= 7.0:
            return "B (Good)"
        elif score >= 6.0:
            return "C (Satisfactory)"
        else:
            return "F (Needs Improvement)"
