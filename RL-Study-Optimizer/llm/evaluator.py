import json
import os
from typing import Dict

# Try to import openai, fallback gracefully if not installed
try:
    import openai
    HAS_OPENAI = True
except ImportError:
    HAS_OPENAI = False

class LLMEvaluator:
    """
    Evaluates student learning using OpenAI API or demonstration mode
    """
    
    def __init__(self, api_key: str = None, model: str = "gpt-4o-mini", demo_mode: bool = False):
        """
        Initialize LLM Evaluator
        
        Args:
            api_key: OpenAI API key
            model: Model to use
            demo_mode: If True, uses demonstration scores (no API needed)
        """
        self.demo_mode = demo_mode
        self.model = model
        
        if not demo_mode and HAS_OPENAI:
            if api_key is None:
                api_key = os.getenv("OPENAI_API_KEY")
            
            if api_key:
                openai.api_key = api_key
                self.has_api = True
            else:
                print("⚠️ OpenAI API key not found. Using demo mode.")
                self.demo_mode = True
                self.has_api = False
        else:
            self.has_api = False
    
    def evaluate_understanding(self, student_response: str) -> Dict[str, float]:
        """
        Evaluates student understanding
        
        Returns:
            Dict with clarity, correctness, depth, and final_score (all 0-10)
        """
        
        if self.demo_mode or not self.has_api:
            return self._generate_demo_scores(student_response)
        
        try:
            prompt = f"""
You are an expert AI evaluator of student learning.

A student provided this explanation:
"{student_response}"

Evaluate on these criteria (0-10 each):
1. CLARITY: How clear is the explanation?
2. CORRECTNESS: Is it factually accurate?
3. DEPTH: How deep is the understanding?

Return ONLY this JSON:
{{"clarity": <0-10>, "correctness": <0-10>, "depth": <0-10>}}
"""
            
            response = openai.ChatCompletion.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a strict but fair educator."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.2,
                max_tokens=100,
                timeout=10
            )
            
            response_text = response['choices'][0]['message']['content'].strip()
            scores = json.loads(response_text)
            
            scores = {
                "clarity": max(0, min(10, float(scores.get("clarity", 5)))),
                "correctness": max(0, min(10, float(scores.get("correctness", 5)))),
                "depth": max(0, min(10, float(scores.get("depth", 5))))
            }
            
            scores["final_score"] = (
                0.3 * scores["clarity"] + 
                0.4 * scores["correctness"] + 
                0.3 * scores["depth"]
            )
            
            return scores
        
        except Exception as e:
            print(f"⚠️ LLM evaluation failed: {e}. Using demo scores.")
            return self._generate_demo_scores(student_response)
    
    def _generate_demo_scores(self, text: str) -> Dict[str, float]:
        """Generate demonstration scores based on text length and complexity"""
        text_len = len(text)
        
        # Score based on response length and structure
        if text_len < 20:
            clarity = 3.0
            correctness = 3.0
            depth = 2.0
        elif text_len < 50:
            clarity = 5.0
            correctness = 4.5
            depth = 4.0
        elif text_len < 100:
            clarity = 7.0
            correctness = 6.5
            depth = 6.0
        elif text_len < 150:
            clarity = 8.0
            correctness = 7.5
            depth = 7.0
        else:
            clarity = 8.5
            correctness = 8.0
            depth = 7.5
        
        # Check for keywords
        keywords = ["because", "example", "explain", "understand", "learn", "concept"]
        keyword_count = sum(1 for kw in keywords if kw.lower() in text.lower())
        
        if keyword_count >= 3:
            clarity += 1.0
            depth += 1.0
        
        scores = {
            "clarity": min(10.0, clarity),
            "correctness": min(10.0, correctness),
            "depth": min(10.0, depth),
        }
        
        scores["final_score"] = (
            0.3 * scores["clarity"] + 
            0.4 * scores["correctness"] + 
            0.3 * scores["depth"]
        )
        
        return scores
