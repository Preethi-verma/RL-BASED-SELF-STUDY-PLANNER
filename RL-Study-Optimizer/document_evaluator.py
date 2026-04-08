from typing import Dict, List
from llm.evaluator import LLMEvaluator

class DocumentEvaluator:
    """Evaluate uploaded study documents"""
    
    def __init__(self, demo_mode: bool = True):
        """Initialize evaluator"""
        self.llm = LLMEvaluator(demo_mode=demo_mode)
    
    def evaluate_document(self, content: str, subject: str, chapter: str = "") -> Dict:
        """Evaluate document content"""
        
        # Analyze content length and structure
        word_count = len(content.split())
        lines = content.split('\n')
        paragraphs = len([l for l in lines if l.strip()])
        
        # Check for key elements
        has_headings = any(line.startswith('#') for line in lines)
        has_examples = self._check_examples(content)
        has_formulas = self._check_formulas(content)
        has_definitions = self._check_definitions(content)
        
        # Use LLM for detailed evaluation
        llm_score = self._get_llm_evaluation(content, subject, chapter)
        
        # Calculate composite score
        content_score = self._calculate_content_score(
            word_count, has_examples, has_formulas, has_definitions, has_headings
        )
        
        structure_score = self._calculate_structure_score(paragraphs, has_headings)
        
        # Weighted average
        final_score = (content_score * 0.4) + (structure_score * 0.3) + (llm_score * 0.3)
        
        # Generate report
        report = {
            'overall_score': round(final_score, 2),
            'content_score': round(content_score, 2),
            'structure_score': round(structure_score, 2),
            'llm_score': round(llm_score, 2),
            'statistics': {
                'word_count': word_count,
                'paragraphs': paragraphs,
                'has_headings': has_headings,
                'has_examples': has_examples,
                'has_formulas': has_formulas,
                'has_definitions': has_definitions
            },
            'metrics': {
                'completeness': self._calculate_completeness(word_count),
                'clarity': self._calculate_clarity(content),
                'organization': self._calculate_organization(has_headings, paragraphs),
                'depth': self._calculate_depth(has_examples, has_formulas, has_definitions)
            },
            'feedback': self._generate_feedback(final_score, content),
            'recommendations': self._generate_recommendations(final_score, report_dict={
                'overall_score': final_score,
                'content_score': content_score,
                'structure_score': structure_score,
                'metrics': {
                    'completeness': self._calculate_completeness(word_count),
                    'clarity': self._calculate_clarity(content),
                    'organization': self._calculate_organization(has_headings, paragraphs),
                    'depth': self._calculate_depth(has_examples, has_formulas, has_definitions)
                }
            })
        }
        
        return report
    
    def _check_examples(self, content: str) -> bool:
        """Check if document has examples"""
        example_keywords = ['example', 'for instance', 'e.g.', 'such as', 'instance', 'case', 'illustration']
        content_lower = content.lower()
        return any(keyword in content_lower for keyword in example_keywords)
    
    def _check_formulas(self, content: str) -> bool:
        """Check if document has formulas/equations"""
        formula_indicators = ['=', '∑', '∫', '√', 'sin', 'cos', 'tan', '²', '³', '°', '→']
        return any(indicator in content for indicator in formula_indicators)
    
    def _check_definitions(self, content: str) -> bool:
        """Check if document has definitions"""
        def_keywords = ['defined as', 'definition', 'is called', 'refers to', 'means', 'known as']
        content_lower = content.lower()
        return any(keyword in content_lower for keyword in def_keywords)
    
    def _get_llm_evaluation(self, content: str, subject: str, chapter: str) -> float:
        """Get LLM-based evaluation"""
        # Prepare evaluation prompt
        prompt = f"""
        Evaluate this {subject} study material{f' on {chapter}' if chapter else ''}.
        Rate the following on a scale of 0-10:
        - Correctness of content
        - Clarity of explanation
        - Completeness of coverage
        - Use of examples
        
        Provide a single overall score (0-10).
        
        Content:
        {content[:1000]}...
        """
        
        # Get LLM score
        scores = self.llm.evaluate_understanding(content[:2000])
        return scores['final_score']
    
    def _calculate_content_score(self, word_count: int, has_examples: bool, 
                                has_formulas: bool, has_definitions: bool, 
                                has_headings: bool) -> float:
        """Calculate content quality score"""
        score = 0
        
        # Word count: 500-5000 is ideal
        if 500 <= word_count <= 5000:
            score += 3
        elif word_count > 200:
            score += 2
        elif word_count > 0:
            score += 1
        
        # Examples: Important
        if has_examples:
            score += 2
        
        # Formulas/Equations
        if has_formulas:
            score += 2
        
        # Definitions
        if has_definitions:
            score += 2
        
        # Structure
        if has_headings:
            score += 1
        
        # Normalize to 0-10
        return min(10, (score / 10) * 10)
    
    def _calculate_structure_score(self, paragraphs: int, has_headings: bool) -> float:
        """Calculate document structure score"""
        score = 0
        
        # Paragraph count
        if paragraphs >= 10:
            score += 3
        elif paragraphs >= 5:
            score += 2
        elif paragraphs > 0:
            score += 1
        
        # Headings
        if has_headings:
            score += 3
        
        # Logical flow (estimate)
        score += 2
        
        return min(10, (score / 8) * 10)
    
    def _calculate_completeness(self, word_count: int) -> float:
        """Calculate completeness percentage"""
        # 500 words = 20%, 2000 words = 80%, 5000+ = 100%
        if word_count >= 5000:
            return 100
        elif word_count >= 2000:
            return 80
        elif word_count >= 1000:
            return 60
        elif word_count >= 500:
            return 40
        elif word_count >= 200:
            return 20
        else:
            return max(5, (word_count / 500) * 20)
    
    def _calculate_clarity(self, content: str) -> float:
        """Estimate clarity based on content analysis"""
        # Short sentences are clearer
        sentences = [s.strip() for s in content.replace('!', '.').replace('?', '.').split('.') if s.strip()]
        
        if not sentences:
            return 5
        
        avg_sentence_length = sum(len(s.split()) for s in sentences) / len(sentences)
        
        # Ideal: 15-20 words per sentence
        if 15 <= avg_sentence_length <= 20:
            return 90
        elif 10 <= avg_sentence_length <= 25:
            return 80
        elif 5 <= avg_sentence_length <= 30:
            return 70
        else:
            return 60
    
    def _calculate_organization(self, has_headings: bool, paragraph_count: int) -> float:
        """Calculate organization score"""
        score = 60
        
        if has_headings:
            score += 20
        
        if paragraph_count >= 5:
            score += 15
        elif paragraph_count >= 3:
            score += 10
        
        return min(100, score)
    
    def _calculate_depth(self, has_examples: bool, has_formulas: bool, has_definitions: bool) -> float:
        """Calculate depth of content"""
        score = 40
        
        if has_definitions:
            score += 20
        
        if has_examples:
            score += 20
        
        if has_formulas:
            score += 20
        
        return min(100, score)
    
    def _generate_feedback(self, score: float, content: str) -> str:
        """Generate feedback based on score"""
        word_count = len(content.split())
        
        if score >= 85:
            return f"""Excellent work! Your document shows comprehensive understanding with well-organized content 
            ({word_count} words). You've included examples, clear explanations, and good structure. This demonstrates 
            strong mastery of the material."""
        
        elif score >= 70:
            return f"""Good effort! Your study material ({word_count} words) covers the main concepts well. 
            The organization is clear and you've included helpful examples. Consider adding more depth 
            or additional examples to strengthen the content further."""
        
        elif score >= 55:
            return f"""Fair attempt! Your document ({word_count} words) covers basic concepts but could be improved. 
            Consider: adding more examples, improving organization with headings, or expanding explanations. 
            The content is on the right track but needs more depth and clarity."""
        
        else:
            return f"""Your document ({word_count} words) covers important points but needs significant improvement. 
            Focus on: organizing content better, adding more examples and definitions, expanding explanations, 
            and ensuring clarity throughout. Start over with a stronger structure."""
    
    def _generate_recommendations(self, score: float, report_dict: Dict) -> List[str]:
        """Generate specific recommendations"""
        recommendations = []
        
        metrics = report_dict.get('metrics', {})
        
        # Recommendations based on metrics
        if metrics.get('completeness', 0) < 50:
            recommendations.append("📝 Expand content: Include more details and examples. Aim for 500+ words.")
        
        if metrics.get('clarity', 0) < 70:
            recommendations.append("✍️ Improve clarity: Use shorter sentences and simpler language where possible.")
        
        if metrics.get('organization', 0) < 70:
            recommendations.append("📋 Better organization: Add headings, use bullet points, and structure logically.")
        
        if metrics.get('depth', 0) < 60:
            recommendations.append("🔍 Add more depth: Include real-world examples, case studies, and detailed explanations.")
        
        # General recommendations
        if score >= 85:
            recommendations.append("🌟 Excellent! Consider creating similar high-quality documents for other chapters.")
        
        elif score >= 70:
            recommendations.append("📚 Good foundation! Review one more time and add a summary section for better retention.")
        
        elif score >= 55:
            recommendations.append("🎯 Focus areas: Prioritize clarity and organization before adding more content.")
        
        else:
            recommendations.append("💡 Suggestions: Rewrite with clear structure, add examples, and define key terms.")
        
        if not recommendations:
            recommendations.append("📖 Review your content one more time and make any final improvements.")
        
        return recommendations
    
    def batch_evaluate(self, documents: List[Dict]) -> List[Dict]:
        """Evaluate multiple documents"""
        results = []
        for doc in documents:
            result = self.evaluate_document(doc.get('content', ''), doc.get('subject', 'General'))
            results.append({
                'filename': doc.get('filename', 'Unknown'),
                'result': result
            })
        return results
