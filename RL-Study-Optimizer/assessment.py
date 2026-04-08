import random
from typing import List, Dict, Tuple

class AssessmentEngine:
    """Assessment/Test engine for evaluating student knowledge"""
    
    ASSESSMENTS_BANK = {
        "Math": {
            "Level 1": [
                {
                    "question": "What is 15 + 23?",
                    "options": ["36", "38", "40", "42"],
                    "correct": 1,
                    "explanation": "15 + 23 = 38. Adding the tens: 10 + 20 = 30, and units: 5 + 3 = 8, so 30 + 8 = 38."
                },
                {
                    "question": "What is 5 × 6?",
                    "options": ["25", "30", "35", "40"],
                    "correct": 1,
                    "explanation": "5 × 6 = 30. Multiplication of 5 and 6 gives 30."
                },
                {
                    "question": "What is 100 ÷ 4?",
                    "options": ["20", "25", "30", "35"],
                    "correct": 1,
                    "explanation": "100 ÷ 4 = 25. Division of 100 by 4 gives 25."
                },
                {
                    "question": "What is 12 - 8?",
                    "options": ["3", "4", "5", "6"],
                    "correct": 1,
                    "explanation": "12 - 8 = 4. Subtracting 8 from 12 gives 4."
                },
                {
                    "question": "What is 3²?",
                    "options": ["6", "8", "9", "12"],
                    "correct": 2,
                    "explanation": "3² = 3 × 3 = 9. A squared number is multiplied by itself."
                }
            ],
            "Level 2": [
                {
                    "question": "Solve: 2x + 5 = 13. What is x?",
                    "options": ["2", "3", "4", "5"],
                    "correct": 2,
                    "explanation": "2x + 5 = 13 → 2x = 8 → x = 4"
                },
                {
                    "question": "What is the area of a rectangle with length 5 and width 3?",
                    "options": ["8", "15", "20", "25"],
                    "correct": 1,
                    "explanation": "Area = length × width = 5 × 3 = 15 square units"
                },
                {
                    "question": "What is √16?",
                    "options": ["2", "3", "4", "5"],
                    "correct": 2,
                    "explanation": "√16 = 4 because 4 × 4 = 16"
                },
                {
                    "question": "Convert 0.5 to a fraction:",
                    "options": ["1/3", "1/2", "2/3", "3/4"],
                    "correct": 1,
                    "explanation": "0.5 = 5/10 = 1/2 in simplest form"
                },
                {
                    "question": "What is 25% of 80?",
                    "options": ["15", "20", "25", "30"],
                    "correct": 1,
                    "explanation": "25% of 80 = 0.25 × 80 = 20"
                }
            ]
        },
        "Physics": {
            "Level 1": [
                {
                    "question": "What is the SI unit of force?",
                    "options": ["Kilogram", "Newton", "Joule", "Watt"],
                    "correct": 1,
                    "explanation": "Newton (N) is the SI unit of force, named after Isaac Newton."
                },
                {
                    "question": "What is acceleration due to gravity on Earth?",
                    "options": ["5 m/s²", "9.8 m/s²", "15 m/s²", "20 m/s²"],
                    "correct": 1,
                    "explanation": "g = 9.8 m/s² (approximately 10 m/s²)"
                },
                {
                    "question": "What is the relationship between force, mass, and acceleration?",
                    "options": ["F = m/a", "F = m + a", "F = m × a", "F = m - a"],
                    "correct": 2,
                    "explanation": "Newton's second law: F = ma (Force = mass × acceleration)"
                },
                {
                    "question": "What is the SI unit of energy?",
                    "options": ["Watt", "Joule", "Newton", "Kilogram"],
                    "correct": 1,
                    "explanation": "Joule (J) is the SI unit of energy and work."
                },
                {
                    "question": "What does velocity measure?",
                    "options": ["Speed only", "Direction only", "Speed and direction", "Acceleration"],
                    "correct": 2,
                    "explanation": "Velocity is a vector quantity that includes both speed and direction."
                }
            ],
            "Level 2": [
                {
                    "question": "A car accelerates at 5 m/s². If it starts from rest, what's its velocity after 4 seconds?",
                    "options": ["10 m/s", "15 m/s", "20 m/s", "25 m/s"],
                    "correct": 2,
                    "explanation": "v = u + at = 0 + 5 × 4 = 20 m/s"
                },
                {
                    "question": "What is the kinetic energy of a 2 kg object moving at 5 m/s?",
                    "options": ["20 J", "25 J", "50 J", "100 J"],
                    "correct": 1,
                    "explanation": "KE = ½mv² = ½ × 2 × 5² = 25 J"
                },
                {
                    "question": "What is the potential energy of a 1 kg mass at height 10 m?",
                    "options": ["50 J", "98 J", "100 J", "200 J"],
                    "correct": 1,
                    "explanation": "PE = mgh = 1 × 9.8 × 10 = 98 J"
                },
                {
                    "question": "If an object travels 100 m in 5 seconds, what's its average speed?",
                    "options": ["15 m/s", "20 m/s", "25 m/s", "30 m/s"],
                    "correct": 1,
                    "explanation": "Speed = distance/time = 100/5 = 20 m/s"
                },
                {
                    "question": "What is the momentum of a 3 kg object moving at 4 m/s?",
                    "options": ["7 kg·m/s", "10 kg·m/s", "12 kg·m/s", "15 kg·m/s"],
                    "correct": 2,
                    "explanation": "Momentum = mass × velocity = 3 × 4 = 12 kg·m/s"
                }
            ]
        },
        "Chemistry": {
            "Level 1": [
                {
                    "question": "What is the chemical formula for water?",
                    "options": ["H2O", "CO2", "O2", "H2O2"],
                    "correct": 0,
                    "explanation": "Water contains 2 hydrogen atoms and 1 oxygen atom: H2O"
                },
                {
                    "question": "What is the atomic number of carbon?",
                    "options": ["6", "8", "12", "14"],
                    "correct": 0,
                    "explanation": "Carbon has atomic number 6, meaning it has 6 protons."
                },
                {
                    "question": "What is the pH of a neutral solution?",
                    "options": ["5", "7", "9", "12"],
                    "correct": 1,
                    "explanation": "A neutral solution has pH = 7 at 25°C."
                },
                {
                    "question": "What type of bond holds atoms together in H2O?",
                    "options": ["Ionic", "Covalent", "Metallic", "Hydrogen"],
                    "correct": 1,
                    "explanation": "Water molecules are held together by covalent bonds."
                },
                {
                    "question": "What is the SI unit of temperature?",
                    "options": ["Celsius", "Fahrenheit", "Kelvin", "Centigrade"],
                    "correct": 2,
                    "explanation": "Kelvin (K) is the SI unit of absolute temperature."
                }
            ],
            "Level 2": [
                {
                    "question": "What is the molar mass of H2O?",
                    "options": ["16 g/mol", "18 g/mol", "20 g/mol", "22 g/mol"],
                    "correct": 1,
                    "explanation": "H: 1×2 + O: 16 = 18 g/mol"
                },
                {
                    "question": "How many moles are in 36 grams of H2O?",
                    "options": ["1 mol", "2 mol", "3 mol", "4 mol"],
                    "correct": 1,
                    "explanation": "Moles = mass/molar mass = 36/18 = 2 mol"
                },
                {
                    "question": "What is the oxidation state of oxygen in H2O?",
                    "options": ["+1", "+2", "-2", "-1"],
                    "correct": 2,
                    "explanation": "Oxygen in H2O has oxidation state -2."
                },
                {
                    "question": "In an endothermic reaction, what happens to energy?",
                    "options": ["Released", "Absorbed", "Unchanged", "Doubled"],
                    "correct": 1,
                    "explanation": "Endothermic reactions absorb energy from surroundings."
                },
                {
                    "question": "What is the pH of an acidic solution?",
                    "options": ["Less than 7", "Equal to 7", "Greater than 7", "Equal to 14"],
                    "correct": 0,
                    "explanation": "An acidic solution has pH < 7 at 25°C."
                }
            ]
        },
        "Programming": {
            "Level 1": [
                {
                    "question": "What does HTML stand for?",
                    "options": ["Hyper Text Markup Language", "High Tech Modern Language", "Home Tool Markup Language", "Hyperlinks and Text Markup Language"],
                    "correct": 0,
                    "explanation": "HTML stands for Hyper Text Markup Language."
                },
                {
                    "question": "What is the syntax for a Python function?",
                    "options": ["function myFunc():", "def myFunc():", "func myFunc():", "define myFunc():"],
                    "correct": 1,
                    "explanation": "Python uses 'def' keyword to define functions."
                },
                {
                    "question": "What is the correct way to declare a variable in JavaScript?",
                    "options": ["var x = 5;", "variable x = 5;", "declare x = 5;", "x = 5:"],
                    "correct": 0,
                    "explanation": "JavaScript uses 'var', 'let', or 'const' to declare variables."
                },
                {
                    "question": "What is the output of: print(2 + 2 * 3) in Python?",
                    "options": ["12", "8", "10", "14"],
                    "correct": 1,
                    "explanation": "Following order of operations: 2 + (2 * 3) = 2 + 6 = 8"
                },
                {
                    "question": "What does SQL stand for?",
                    "options": ["Standard Query Language", "Structured Query Language", "Simple Quick Language", "System Query Language"],
                    "correct": 1,
                    "explanation": "SQL stands for Structured Query Language."
                }
            ],
            "Level 2": [
                {
                    "question": "What is the time complexity of binary search?",
                    "options": ["O(n)", "O(log n)", "O(n²)", "O(1)"],
                    "correct": 1,
                    "explanation": "Binary search has logarithmic time complexity O(log n)."
                },
                {
                    "question": "What is the difference between 'let' and 'var' in JavaScript?",
                    "options": ["No difference", "'let' has block scope, 'var' has function scope", "'var' is faster", "They are identical"],
                    "correct": 1,
                    "explanation": "'let' has block scope while 'var' has function scope."
                },
                {
                    "question": "What is the purpose of a hash table?",
                    "options": ["Store ordered data", "Map keys to values for fast lookup", "Sort data", "Compress data"],
                    "correct": 1,
                    "explanation": "Hash tables provide O(1) average time for lookup operations."
                },
                {
                    "question": "What is inheritance in OOP?",
                    "options": ["Creating multiple objects", "A class inheriting properties from another class", "Storing data", "Copying code"],
                    "correct": 1,
                    "explanation": "Inheritance allows a class to inherit properties and methods from a parent class."
                },
                {
                    "question": "What does API stand for?",
                    "options": ["Advanced Programming Interface", "Application Programming Interface", "Applied Program Integration", "Automated Process Interface"],
                    "correct": 1,
                    "explanation": "API stands for Application Programming Interface."
                }
            ]
        },
        "Biology": {
            "Level 1": [
                {
                    "question": "What is the basic unit of life?",
                    "options": ["Atom", "Molecule", "Cell", "Tissue"],
                    "correct": 2,
                    "explanation": "The cell is the basic structural and functional unit of all living organisms."
                },
                {
                    "question": "What is photosynthesis?",
                    "options": ["Breakdown of glucose", "Production of glucose using light energy", "Absorption of oxygen", "Release of carbon dioxide"],
                    "correct": 1,
                    "explanation": "Photosynthesis is the process by which plants convert light energy into chemical energy (glucose)."
                },
                {
                    "question": "What is the powerhouse of the cell?",
                    "options": ["Nucleus", "Mitochondria", "Chloroplast", "Ribosome"],
                    "correct": 1,
                    "explanation": "Mitochondria is known as the powerhouse of the cell as it produces ATP."
                },
                {
                    "question": "How many chromosomes do humans have?",
                    "options": ["23", "46", "48", "52"],
                    "correct": 1,
                    "explanation": "Humans have 46 chromosomes (23 pairs)."
                },
                {
                    "question": "What is DNA?",
                    "options": ["Deoxyribose Nucleic Acid", "Deoxyribonucleic Acid", "Dioxyribose Nucleic Acid", "Dynamic Nucleic Acid"],
                    "correct": 1,
                    "explanation": "DNA stands for Deoxyribonucleic Acid, the molecule of heredity."
                }
            ],
            "Level 2": [
                {
                    "question": "What is the process by which cells divide to form two identical cells?",
                    "options": ["Meiosis", "Mitosis", "Cytokinesis", "Apoptosis"],
                    "correct": 1,
                    "explanation": "Mitosis is the process of cell division that produces two identical daughter cells."
                },
                {
                    "question": "What is the function of ribosomes?",
                    "options": ["Store energy", "Produce proteins", "Break down waste", "Store genetic information"],
                    "correct": 1,
                    "explanation": "Ribosomes are the site of protein synthesis."
                },
                {
                    "question": "What are enzymes?",
                    "options": ["Carbohydrates", "Lipids", "Proteins that catalyze reactions", "Nucleic acids"],
                    "correct": 2,
                    "explanation": "Enzymes are proteins that act as biological catalysts."
                },
                {
                    "question": "What is the process of breaking down glucose for energy?",
                    "options": ["Photosynthesis", "Glycolysis", "Fermentation", "Respiration"],
                    "correct": 1,
                    "explanation": "Glycolysis is the metabolic pathway that converts glucose into pyruvate."
                },
                {
                    "question": "What is the role of the immune system?",
                    "options": ["Produce energy", "Defend against pathogens", "Store nutrients", "Transport oxygen"],
                    "correct": 1,
                    "explanation": "The immune system protects the body from disease-causing pathogens."
                }
            ]
        }
    }
    
    def get_assessment(self, subject: str, difficulty: str) -> List[Dict]:
        """Get assessment questions"""
        if subject in self.ASSESSMENTS_BANK and difficulty in self.ASSESSMENTS_BANK[subject]:
            questions = self.ASSESSMENTS_BANK[subject][difficulty]
            return random.sample(questions, min(5, len(questions)))
        return []
    
    def score_assessment(self, questions: List[Dict], user_answers: List[int]) -> Tuple[float, int, int]:
        """Score assessment and return (percentage, correct, total)"""
        correct = 0
        for i, question in enumerate(questions):
            if i < len(user_answers) and user_answers[i] == question['correct']:
                correct += 1
        
        percentage = (correct / len(questions)) * 100 if questions else 0
        return percentage, correct, len(questions)
    
    def generate_feedback(self, subject: str, score: float, correct: int, total: int) -> Tuple[str, str]:
        """Generate feedback and recommendations based on performance"""
        percentage = (correct / total) * 100 if total > 0 else 0
        
        if percentage >= 80:
            feedback = f"Excellent performance! You scored {percentage:.1f}% on the {subject} assessment. You've demonstrated strong mastery of the concepts."
            recommendations = "• Review advanced topics to deepen your understanding\n• Consider challenging yourself with harder questions\n• Help peers understand these concepts to reinforce your knowledge"
        elif percentage >= 60:
            feedback = f"Good effort! You scored {percentage:.1f}% on the {subject} assessment. You have a solid understanding of most concepts."
            recommendations = "• Review the topics where you had difficulty\n• Practice more problems on weak areas\n• Create flashcards for key concepts"
        elif percentage >= 40:
            feedback = f"Fair attempt! You scored {percentage:.1f}% on the {subject} assessment. Some concepts need more attention."
            recommendations = "• Focus on fundamentals and core concepts\n• Create a detailed study plan for weak areas\n• Consider studying with a peer or tutor"
        else:
            feedback = f"Keep trying! You scored {percentage:.1f}% on the {subject} assessment. This is a good starting point for learning."
            recommendations = "• Review basic concepts from the beginning\n• Study one topic at a time thoroughly\n• Use external resources like videos or tutorials\n• Don't hesitate to seek help from instructors"
        
        return feedback, recommendations
