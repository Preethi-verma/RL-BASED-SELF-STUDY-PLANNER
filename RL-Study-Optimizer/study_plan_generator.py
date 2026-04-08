from typing import Dict, List

class StudyPlanGenerator:
    """Generate personalized study plans based on assessment results"""
    
    STUDY_TOPICS = {
        "Math": {
            "Level 1": [
                {"topic": "Basic Arithmetic", "duration": 5, "description": "Addition, subtraction, multiplication, division"},
                {"topic": "Fractions and Decimals", "duration": 7, "description": "Understanding and converting between fractions and decimals"},
                {"topic": "Percentages", "duration": 5, "description": "Calculating percentages and percentage changes"},
                {"topic": "Basic Algebra", "duration": 8, "description": "Simple equations and variable manipulation"},
                {"topic": "Geometry Basics", "duration": 6, "description": "Shapes, areas, and perimeters"}
            ],
            "Level 2": [
                {"topic": "Linear Equations", "duration": 10, "description": "Solving and graphing linear equations"},
                {"topic": "Quadratic Equations", "duration": 12, "description": "Solving quadratic equations and understanding parabolas"},
                {"topic": "Exponents and Radicals", "duration": 8, "description": "Working with powers and roots"},
                {"topic": "Sequences and Series", "duration": 10, "description": "Understanding arithmetic and geometric sequences"},
                {"topic": "Trigonometry", "duration": 12, "description": "Sine, cosine, and tangent functions"}
            ]
        },
        "Physics": {
            "Level 1": [
                {"topic": "Motion and Forces", "duration": 10, "description": "Newton's laws of motion"},
                {"topic": "Energy and Work", "duration": 8, "description": "Kinetic and potential energy"},
                {"topic": "Momentum", "duration": 6, "description": "Conservation of momentum"},
                {"topic": "Simple Machines", "duration": 7, "description": "Levers, pulleys, and mechanical advantage"},
                {"topic": "Waves and Sound", "duration": 9, "description": "Properties of waves and sound propagation"}
            ],
            "Level 2": [
                {"topic": "Electricity and Magnetism", "duration": 12, "description": "Electric fields and magnetic forces"},
                {"topic": "Optics", "duration": 10, "description": "Light behavior and lens systems"},
                {"topic": "Thermodynamics", "duration": 11, "description": "Heat, temperature, and entropy"},
                {"topic": "Quantum Mechanics", "duration": 15, "description": "Atomic structure and quantum theory"},
                {"topic": "Relativity", "duration": 13, "description": "Special and general relativity"}
            ]
        },
        "Chemistry": {
            "Level 1": [
                {"topic": "Atomic Structure", "duration": 8, "description": "Atoms, electrons, and periodic table"},
                {"topic": "Chemical Bonds", "duration": 8, "description": "Ionic and covalent bonding"},
                {"topic": "Chemical Reactions", "duration": 10, "description": "Types of reactions and balancing equations"},
                {"topic": "Stoichiometry", "duration": 9, "description": "Molar relationships in reactions"},
                {"topic": "Acids and Bases", "duration": 8, "description": "pH and acid-base chemistry"}
            ],
            "Level 2": [
                {"topic": "Thermochemistry", "duration": 10, "description": "Enthalpy and energy changes"},
                {"topic": "Equilibrium", "duration": 11, "description": "Chemical equilibrium and Le Chatelier's principle"},
                {"topic": "Kinetics", "duration": 10, "description": "Reaction rates and mechanisms"},
                {"topic": "Electrochemistry", "duration": 11, "description": "Redox reactions and electrodes"},
                {"topic": "Organic Chemistry", "duration": 15, "description": "Carbon compounds and structures"}
            ]
        },
        "Biology": {
            "Level 1": [
                {"topic": "Cell Structure", "duration": 8, "description": "Prokaryotic and eukaryotic cells"},
                {"topic": "Cell Division", "duration": 9, "description": "Mitosis and meiosis"},
                {"topic": "Genetics", "duration": 10, "description": "Inheritance and Mendelian genetics"},
                {"topic": "Photosynthesis", "duration": 8, "description": "Light and dark reactions"},
                {"topic": "Respiration", "duration": 8, "description": "Aerobic and anaerobic respiration"}
            ],
            "Level 2": [
                {"topic": "Molecular Biology", "duration": 12, "description": "DNA replication and protein synthesis"},
                {"topic": "Evolution", "duration": 11, "description": "Natural selection and speciation"},
                {"topic": "Ecology", "duration": 10, "description": "Ecosystems and food chains"},
                {"topic": "Human Systems", "duration": 11, "description": "Anatomy and physiology"},
                {"topic": "Biotechnology", "duration": 12, "description": "Genetic engineering and applications"}
            ]
        },
        "Programming": {
            "Level 1": [
                {"topic": "Python Basics", "duration": 10, "description": "Variables, data types, and operators"},
                {"topic": "Control Flow", "duration": 8, "description": "Conditionals and loops"},
                {"topic": "Functions", "duration": 9, "description": "Defining and using functions"},
                {"topic": "Data Structures", "duration": 10, "description": "Lists, dictionaries, and sets"},
                {"topic": "File Handling", "duration": 7, "description": "Reading and writing files"}
            ],
            "Level 2": [
                {"topic": "Object-Oriented Programming", "duration": 12, "description": "Classes, objects, and inheritance"},
                {"topic": "Web Development", "duration": 15, "description": "HTML, CSS, and JavaScript"},
                {"topic": "Databases", "duration": 11, "description": "SQL and database design"},
                {"topic": "Algorithms", "duration": 13, "description": "Sorting and searching algorithms"},
                {"topic": "APIs and Frameworks", "duration": 12, "description": "REST APIs and web frameworks"}
            ]
        }
    }
    
    def generate_plan(self, subject: str, difficulty_level: int, score: float) -> Dict:
        """Generate personalized study plan based on performance"""
        difficulty_key = f"Level {difficulty_level}"
        
        if subject not in self.STUDY_TOPICS or difficulty_key not in self.STUDY_TOPICS[subject]:
            return {}
        
        topics = self.STUDY_TOPICS[subject][difficulty_key]
        
        # Adjust plan based on score
        if score >= 80:
            # Advanced topics - move to next level
            intensity = "Low"
            focus_areas = topics  # All topics for deeper understanding
            daily_hours = 1.5
            study_frequency = 3  # days per week
        elif score >= 60:
            # Moderate intensity - review and advance
            intensity = "Medium"
            focus_areas = topics[: len(topics) // 2 + 1]  # Focus on first half + bonus
            daily_hours = 2.0
            study_frequency = 4  # days per week
        elif score >= 40:
            # High intensity - focus on fundamentals
            intensity = "High"
            focus_areas = topics[: len(topics) // 2]  # First half only
            daily_hours = 2.5
            study_frequency = 5  # days per week
        else:
            # Critical - intensive focus on basics
            intensity = "Very High"
            focus_areas = topics[: 2]  # Only first two topics
            daily_hours = 3.0
            study_frequency = 6  # days per week
        
        # Calculate total duration
        total_duration_days = sum(t['duration'] for t in focus_areas)
        total_weeks = (total_duration_days + (daily_hours * 5 * study_frequency / 60)) / 7
        
        return {
            'subject': subject,
            'difficulty_level': difficulty_level,
            'performance_score': score,
            'study_intensity': intensity,
            'daily_study_hours': daily_hours,
            'study_frequency': f"{study_frequency} days/week",
            'estimated_duration_weeks': round(total_weeks, 1),
            'topics': [
                {
                    'name': topic['topic'],
                    'duration_hours': topic['duration'],
                    'description': topic['description'],
                    'priority': 'High' if i < 2 else 'Medium' if i < 4 else 'Low'
                }
                for i, topic in enumerate(focus_areas)
            ]
        }
    
    def get_daily_schedule(self, plan: Dict) -> List[Dict]:
        """Generate a weekly schedule based on the plan"""
        if not plan or 'topics' not in plan:
            return []
        
        daily_hours = plan['daily_study_hours']
        study_frequency = int(plan['study_frequency'].split()[0])
        topics = plan['topics']
        
        schedule = []
        days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        study_day_count = 0
        topic_index = 0
        
        for day in days:
            if study_day_count < study_frequency:
                if topic_index < len(topics):
                    topic = topics[topic_index]
                    schedule.append({
                        'day': day,
                        'topic': topic['name'],
                        'focus_areas': topic['description'],
                        'duration_hours': daily_hours,
                        'study_type': self._get_study_type(topic_index % 3),
                        'break_schedule': self._get_break_schedule(daily_hours)
                    })
                    
                    # Move to next topic if enough time allocated
                    if daily_hours >= topic['duration_hours']:
                        topic_index += 1
                    
                    study_day_count += 1
            else:
                schedule.append({
                    'day': day,
                    'topic': 'Rest Day',
                    'focus_areas': 'Review previous topics (optional)',
                    'duration_hours': 0,
                    'study_type': 'Review/Rest',
                    'break_schedule': 'No formal study'
                })
                study_day_count = 0  # Reset for next week
        
        return schedule
    
    def _get_study_type(self, index: int) -> str:
        """Get study method based on index"""
        methods = [
            'Conceptual Learning (watch tutorials, read theory)',
            'Practice (solve problems, complete exercises)',
            'Application (project work, real-world problems)'
        ]
        return methods[index % 3]
    
    def _get_break_schedule(self, daily_hours: float) -> str:
        """Generate break schedule using Pomodoro technique"""
        if daily_hours <= 2:
            return "25 min study + 5 min break, repeat 4 times"
        elif daily_hours <= 3:
            return "25 min study + 5 min break, 2-3 cycles; 15 min long break; repeat"
        else:
            return "Multiple Pomodoro cycles with 5-15 min breaks every 25-50 min"
    
    def get_milestones(self, plan: Dict) -> List[Dict]:
        """Get learning milestones for progress tracking"""
        if not plan or 'topics' not in plan:
            return []
        
        topics = plan['topics']
        duration_weeks = plan['estimated_duration_weeks']
        milestones = []
        
        # Create milestones for every 25% progress
        total_topics = len(topics)
        milestone_interval = max(1, total_topics // 4)
        
        for i in range(0, total_topics, milestone_interval):
            percentage = min(100, int((i / total_topics) * 100))
            week = min(int((i / total_topics) * duration_weeks), int(duration_weeks))
            
            milestones.append({
                'milestone': f"{percentage}% Complete",
                'week': week,
                'topics_completed': i,
                'remaining_topics': total_topics - i,
                'expected_date': f"Week {week + 1}",
                'checkpoint_test': True if i % 2 == 0 else False
            })
        
        # Always add final milestone
        milestones.append({
            'milestone': "100% Complete",
            'week': int(duration_weeks),
            'topics_completed': total_topics,
            'remaining_topics': 0,
            'expected_date': f"Week {int(duration_weeks) + 1}",
            'checkpoint_test': True
        })
        
        return milestones
