import sqlite3
import hashlib
import os
from datetime import datetime
from typing import Optional, List, Dict

DB_PATH = "study_system.db"

class Database:
    """Database manager for the RL Study Optimizer system"""
    
    def __init__(self, db_path: str = DB_PATH):
        self.db_path = db_path
        self.init_db()
    
    def init_db(self):
        """Initialize database with all required tables"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Users table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_login TIMESTAMP
            )
        ''')
        
        # Assessments table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS assessments (
                assessment_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                assessment_type TEXT NOT NULL,
                score REAL NOT NULL,
                total_questions INTEGER NOT NULL,
                correct_answers INTEGER NOT NULL,
                subject TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                time_taken INTEGER,
                FOREIGN KEY (user_id) REFERENCES users(user_id)
            )
        ''')
        
        # Study Plans table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS study_plans (
                plan_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                subject TEXT NOT NULL,
                difficulty_level INTEGER NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP,
                status TEXT DEFAULT 'active',
                total_duration INTEGER,
                FOREIGN KEY (user_id) REFERENCES users(user_id)
            )
        ''')
        
        # Study Sessions table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS study_sessions (
                session_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                plan_id INTEGER,
                subject TEXT NOT NULL,
                duration INTEGER NOT NULL,
                focus_level REAL NOT NULL,
                retention_gained REAL NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                completed BOOLEAN DEFAULT 0,
                FOREIGN KEY (user_id) REFERENCES users(user_id),
                FOREIGN KEY (plan_id) REFERENCES study_plans(plan_id)
            )
        ''')
        
        # Progress tracking table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS progress (
                progress_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                subject TEXT NOT NULL,
                week_number INTEGER NOT NULL,
                avg_score REAL NOT NULL,
                total_study_hours REAL NOT NULL,
                improvement_percentage REAL NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(user_id)
            )
        ''')
        
        # Feedback table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS feedback (
                feedback_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                assessment_id INTEGER,
                feedback_text TEXT NOT NULL,
                recommendations TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(user_id),
                FOREIGN KEY (assessment_id) REFERENCES assessments(assessment_id)
            )
        ''')
        
        # Documents table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS documents (
                document_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                filename TEXT NOT NULL,
                subject TEXT NOT NULL,
                chapter TEXT,
                file_path TEXT NOT NULL,
                file_size INTEGER,
                word_count INTEGER,
                content_preview TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(user_id)
            )
        ''')
        
        # Document evaluations table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS document_evaluations (
                evaluation_id INTEGER PRIMARY KEY AUTOINCREMENT,
                document_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                overall_score REAL NOT NULL,
                content_score REAL NOT NULL,
                structure_score REAL NOT NULL,
                llm_score REAL NOT NULL,
                completeness_rating REAL NOT NULL,
                clarity_rating REAL NOT NULL,
                organization_rating REAL NOT NULL,
                depth_rating REAL NOT NULL,
                feedback_text TEXT NOT NULL,
                recommendations TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (document_id) REFERENCES documents(document_id),
                FOREIGN KEY (user_id) REFERENCES users(user_id)
            )
        ''')
        
        # Education levels
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS education_levels (
                level_id INTEGER PRIMARY KEY AUTOINCREMENT,
                level_name TEXT UNIQUE NOT NULL,
                description TEXT,
                difficulty INTEGER DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Courses
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS courses (
                course_id INTEGER PRIMARY KEY AUTOINCREMENT,
                course_name TEXT NOT NULL,
                course_code TEXT UNIQUE NOT NULL,
                level_id INTEGER NOT NULL,
                stream_id INTEGER,
                description TEXT,
                duration_weeks INTEGER DEFAULT 8,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (level_id) REFERENCES education_levels(level_id),
                FOREIGN KEY (stream_id) REFERENCES streams(stream_id)
            )
        ''')
        
        # Streams (for Degree level)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS streams (
                stream_id INTEGER PRIMARY KEY AUTOINCREMENT,
                stream_name TEXT UNIQUE NOT NULL,
                level_id INTEGER NOT NULL,
                description TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (level_id) REFERENCES education_levels(level_id)
            )
        ''')
        
        # User Education Profile
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_education_profile (
                profile_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL UNIQUE,
                level_id INTEGER,
                stream_id INTEGER,
                inferred_level TEXT,
                document_analysis_score REAL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(user_id),
                FOREIGN KEY (level_id) REFERENCES education_levels(level_id),
                FOREIGN KEY (stream_id) REFERENCES streams(stream_id)
            )
        ''')
        
        # User Courses (M2M relationship)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_courses (
                user_course_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                course_id INTEGER NOT NULL,
                enrollment_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                completion_percentage REAL DEFAULT 0,
                status TEXT DEFAULT 'active',
                FOREIGN KEY (user_id) REFERENCES users(user_id),
                FOREIGN KEY (course_id) REFERENCES courses(course_id),
                UNIQUE(user_id, course_id)
            )
        ''')
        
        # Populate education levels
        cursor.execute("SELECT COUNT(*) FROM education_levels")
        if cursor.fetchone()[0] == 0:
            cursor.execute('''
                INSERT INTO education_levels (level_name, description, difficulty)
                VALUES (?, ?, ?), (?, ?, ?), (?, ?, ?)
            ''', (
                '🏫 School', 'High School Level (Grades 9-12)', 1,
                '🎓 PUC', 'Pre-University College (Intermediate)', 2,
                '🏢 Degree', 'College/University Degree Level', 3
            ))
        
        # Populate courses for School level
        cursor.execute("SELECT COUNT(*) FROM courses")
        if cursor.fetchone()[0] == 0:
            courses_data = [
                # School level
                ('Mathematics', 'SCH-MATH-101', 1, 'Algebra, Geometry, Trigonometry', 8),
                ('Physics', 'SCH-PHY-101', 1, 'Mechanics, Heat, Light', 8),
                ('Chemistry', 'SCH-CHM-101', 1, 'Organic, Inorganic Chemistry', 8),
                ('Biology', 'SCH-BIO-101', 1, 'Cell Biology, Human Physiology', 8),
                ('English', 'SCH-ENG-101', 1, 'Literature and Composition', 8),
                
                # PUC level
                ('Advanced Mathematics', 'PUC-MATH-201', 2, 'Calculus, Linear Algebra', 10),
                ('Physics Advanced', 'PUC-PHY-201', 2, 'Thermodynamics, Electromagnetism', 10),
                ('Chemistry Advanced', 'PUC-CHM-201', 2, 'Physical Chemistry, Reactions', 10),
                ('Biology Advanced', 'PUC-BIO-201', 2, 'Genetics, Evolution, Ecology', 10),
                ('Computer Science', 'PUC-CS-201', 2, 'Programming Basics, Data Structures', 10),
                
                # Degree level
                ('Calculus & Analysis', 'DEG-MATH-301', 3, 'Real Analysis, Complex Analysis', 12),
                ('Quantum Physics', 'DEG-PHY-301', 3, 'Wave Functions, Quantum Mechanics', 12),
                ('Organic Synthesis', 'DEG-CHM-301', 3, 'Reaction Mechanisms, Synthesis', 12),
                ('Molecular Biology', 'DEG-BIO-301', 3, 'Molecular Genetics, Protein Structure', 12),
                ('Algorithms', 'DEG-CS-301', 3, 'Algorithm Design, Optimization', 12),
                ('Software Engineering', 'DEG-CS-302', 3, 'Design Patterns, Architecture', 12),
            ]
            
            for course in courses_data:
                cursor.execute('''
                    INSERT INTO courses (course_name, course_code, level_id, description, duration_weeks)
                    VALUES (?, ?, ?, ?, ?)
                ''', course)
        
        conn.commit()
        conn.close()
    
    def hash_password(self, password: str) -> str:
        """Hash password with SHA256"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    # ===== USER MANAGEMENT =====
    
    def register_user(self, username: str, email: str, password: str) -> bool:
        """Register a new user"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            password_hash = self.hash_password(password)
            
            cursor.execute('''
                INSERT INTO users (username, email, password_hash)
                VALUES (?, ?, ?)
            ''', (username, email, password_hash))
            
            conn.commit()
            conn.close()
            return True
        except sqlite3.IntegrityError:
            return False
    
    def verify_user(self, username: str, password: str) -> Optional[int]:
        """Verify user credentials and return user_id"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        password_hash = self.hash_password(password)
        
        cursor.execute('''
            SELECT user_id FROM users 
            WHERE username = ? AND password_hash = ?
        ''', (username, password_hash))
        
        result = cursor.fetchone()
        
        if result:
            user_id = result[0]
            # Update last login
            cursor.execute('''
                UPDATE users SET last_login = CURRENT_TIMESTAMP 
                WHERE user_id = ?
            ''', (user_id,))
            conn.commit()
            conn.close()
            return user_id
        
        conn.close()
        return None
    
    def get_user(self, user_id: int) -> Optional[Dict]:
        """Get user details"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT user_id, username, email, created_at, last_login
            FROM users WHERE user_id = ?
        ''', (user_id,))
        
        result = cursor.fetchone()
        conn.close()
        
        if result:
            return {
                'user_id': result[0],
                'username': result[1],
                'email': result[2],
                'created_at': result[3],
                'last_login': result[4]
            }
        return None
    
    # ===== ASSESSMENT MANAGEMENT =====
    
    def save_assessment(self, user_id: int, assessment_type: str, subject: str,
                       score: float, total_questions: int, correct_answers: int,
                       time_taken: int) -> int:
        """Save assessment results"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO assessments 
            (user_id, assessment_type, subject, score, total_questions, correct_answers, time_taken)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (user_id, assessment_type, subject, score, total_questions, correct_answers, time_taken))
        
        assessment_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return assessment_id
    
    def get_user_assessments(self, user_id: int, subject: Optional[str] = None) -> List[Dict]:
        """Get all assessments for a user"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        if subject:
            cursor.execute('''
                SELECT assessment_id, assessment_type, subject, score, 
                       total_questions, correct_answers, time_taken, created_at
                FROM assessments WHERE user_id = ? AND subject = ?
                ORDER BY created_at DESC
            ''', (user_id, subject))
        else:
            cursor.execute('''
                SELECT assessment_id, assessment_type, subject, score, 
                       total_questions, correct_answers, time_taken, created_at
                FROM assessments WHERE user_id = ?
                ORDER BY created_at DESC
            ''', (user_id,))
        
        results = cursor.fetchall()
        conn.close()
        
        assessments = []
        for row in results:
            assessments.append({
                'assessment_id': row[0],
                'type': row[1],
                'subject': row[2],
                'score': row[3],
                'total_questions': row[4],
                'correct_answers': row[5],
                'time_taken': row[6],
                'created_at': row[7]
            })
        
        return assessments
    
    # ===== STUDY PLAN MANAGEMENT =====
    
    def create_study_plan(self, user_id: int, subject: str, difficulty_level: int,
                         total_duration: int) -> int:
        """Create a new study plan"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO study_plans 
            (user_id, subject, difficulty_level, total_duration)
            VALUES (?, ?, ?, ?)
        ''', (user_id, subject, difficulty_level, total_duration))
        
        plan_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return plan_id
    
    def get_active_study_plan(self, user_id: int, subject: str) -> Optional[Dict]:
        """Get active study plan for user"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT plan_id, subject, difficulty_level, total_duration, created_at
            FROM study_plans 
            WHERE user_id = ? AND subject = ? AND status = 'active'
            ORDER BY created_at DESC LIMIT 1
        ''', (user_id, subject))
        
        result = cursor.fetchone()
        conn.close()
        
        if result:
            return {
                'plan_id': result[0],
                'subject': result[1],
                'difficulty_level': result[2],
                'total_duration': result[3],
                'created_at': result[4]
            }
        return None
    
    # ===== SESSION MANAGEMENT =====
    
    def save_session(self, user_id: int, subject: str, duration: int,
                    focus_level: float, retention_gained: float, plan_id: Optional[int] = None) -> int:
        """Save a study session"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO study_sessions 
            (user_id, plan_id, subject, duration, focus_level, retention_gained, completed)
            VALUES (?, ?, ?, ?, ?, ?, 1)
        ''', (user_id, plan_id, subject, duration, focus_level, retention_gained))
        
        session_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return session_id
    
    # ===== PROGRESS TRACKING =====
    
    def save_progress(self, user_id: int, subject: str, week_number: int,
                     avg_score: float, total_study_hours: float, improvement_percentage: float):
        """Save weekly progress"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO progress 
            (user_id, subject, week_number, avg_score, total_study_hours, improvement_percentage)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (user_id, subject, week_number, avg_score, total_study_hours, improvement_percentage))
        
        conn.commit()
        conn.close()
    
    def get_user_progress(self, user_id: int, subject: str) -> List[Dict]:
        """Get progress history for a user"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT progress_id, week_number, avg_score, total_study_hours, 
                   improvement_percentage, created_at
            FROM progress 
            WHERE user_id = ? AND subject = ?
            ORDER BY week_number
        ''', (user_id, subject))
        
        results = cursor.fetchall()
        conn.close()
        
        progress_list = []
        for row in results:
            progress_list.append({
                'week': row[1],
                'avg_score': row[2],
                'study_hours': row[3],
                'improvement': row[4],
                'date': row[5]
            })
        
        return progress_list
    
    # ===== FEEDBACK MANAGEMENT =====
    
    def save_feedback(self, user_id: int, assessment_id: int, feedback_text: str,
                     recommendations: str):
        """Save feedback and recommendations"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO feedback 
            (user_id, assessment_id, feedback_text, recommendations)
            VALUES (?, ?, ?, ?)
        ''', (user_id, assessment_id, feedback_text, recommendations))
        
        conn.commit()
        conn.close()
    
    def get_feedback(self, user_id: int, assessment_id: int) -> Optional[Dict]:
        """Get feedback for an assessment"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT feedback_text, recommendations, created_at
            FROM feedback 
            WHERE user_id = ? AND assessment_id = ?
            ORDER BY created_at DESC LIMIT 1
        ''', (user_id, assessment_id))
        
        result = cursor.fetchone()
        conn.close()
        
        if result:
            return {
                'feedback': result[0],
                'recommendations': result[1],
                'created_at': result[2]
            }
        return None
    
    # ===== DOCUMENT MANAGEMENT =====
    
    def save_document(self, user_id: int, filename: str, subject: str, 
                     file_path: str, file_size: int, word_count: int, 
                     content_preview: str = "", chapter: str = "") -> int:
        """Save document information"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO documents 
            (user_id, filename, subject, chapter, file_path, file_size, word_count, content_preview)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (user_id, filename, subject, chapter, file_path, file_size, word_count, content_preview))
        
        document_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return document_id
    
    def get_user_documents(self, user_id: int, subject: Optional[str] = None, limit: int = None) -> List[Dict]:
        """Get all documents uploaded by user"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        if subject:
            query = '''
                SELECT document_id, filename, subject, chapter, file_size, 
                       word_count, created_at
                FROM documents WHERE user_id = ? AND subject = ?
                ORDER BY created_at DESC
            '''
            if limit:
                query += f" LIMIT {limit}"
            cursor.execute(query, (user_id, subject))
        else:
            query = '''
                SELECT document_id, filename, subject, chapter, file_size, 
                       word_count, created_at
                FROM documents WHERE user_id = ?
                ORDER BY created_at DESC
            '''
            if limit:
                query += f" LIMIT {limit}"
            cursor.execute(query, (user_id,))
        
        results = cursor.fetchall()
        conn.close()
        
        documents = []
        for row in results:
            documents.append({
                'document_id': row[0],
                'filename': row[1],
                'subject': row[2],
                'chapter': row[3],
                'file_size': row[4],
                'word_count': row[5],
                'created_at': row[6]
            })
        
        return documents
    
    def get_document(self, document_id: int) -> Optional[Dict]:
        """Get document details"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT document_id, user_id, filename, subject, chapter, 
                   file_path, file_size, word_count, created_at
            FROM documents WHERE document_id = ?
        ''', (document_id,))
        
        result = cursor.fetchone()
        conn.close()
        
        if result:
            return {
                'document_id': result[0],
                'user_id': result[1],
                'filename': result[2],
                'subject': result[3],
                'chapter': result[4],
                'file_path': result[5],
                'file_size': result[6],
                'word_count': result[7],
                'created_at': result[8]
            }
        return None
    
    def save_document_evaluation(self, document_id: int, user_id: int, 
                                overall_score: float, content_score: float,
                                structure_score: float, llm_score: float,
                                completeness: float, clarity: float,
                                organization: float, depth: float,
                                feedback_text: str, recommendations: str) -> int:
        """Save document evaluation results"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO document_evaluations 
            (document_id, user_id, overall_score, content_score, structure_score, 
             llm_score, completeness_rating, clarity_rating, organization_rating, 
             depth_rating, feedback_text, recommendations)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (document_id, user_id, overall_score, content_score, structure_score,
              llm_score, completeness, clarity, organization, depth, 
              feedback_text, recommendations))
        
        evaluation_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return evaluation_id
    
    def get_document_evaluation(self, document_id: int) -> Optional[Dict]:
        """Get evaluation for a document"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT evaluation_id, overall_score, content_score, structure_score, 
                   llm_score, completeness_rating, clarity_rating, organization_rating,
                   depth_rating, feedback_text, recommendations, created_at
            FROM document_evaluations 
            WHERE document_id = ?
            ORDER BY created_at DESC LIMIT 1
        ''', (document_id,))
        
        result = cursor.fetchone()
        conn.close()
        
        if result:
            return {
                'evaluation_id': result[0],
                'overall_score': result[1],
                'content_score': result[2],
                'structure_score': result[3],
                'llm_score': result[4],
                'completeness': result[5],
                'clarity': result[6],
                'organization': result[7],
                'depth': result[8],
                'feedback': result[9],
                'recommendations': result[10],
                'created_at': result[11]
            }
        return None
    
    def get_user_document_evaluations(self, user_id: int) -> List[Dict]:
        """Get all document evaluations for a user"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT de.evaluation_id, d.filename, d.subject, de.overall_score,
                   de.created_at, d.document_id
            FROM document_evaluations de
            JOIN documents d ON de.document_id = d.document_id
            WHERE de.user_id = ?
            ORDER BY de.created_at DESC
        ''', (user_id,))
        
        results = cursor.fetchall()
        conn.close()
        
        evaluations = []
        for row in results:
            evaluations.append({
                'evaluation_id': row[0],
                'filename': row[1],
                'subject': row[2],
                'score': row[3],
                'created_at': row[4],
                'document_id': row[5]
            })
        
        return evaluations
    
    # ===== EDUCATION PROFILE MANAGEMENT =====
    
    def create_education_profile(self, user_id: int, level_id: Optional[int] = None,
                                inferred_level: Optional[str] = None,
                                document_score: Optional[float] = None) -> int:
        """Create or update user education profile"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Check if profile exists
        cursor.execute("SELECT profile_id FROM user_education_profile WHERE user_id = ?", (user_id,))
        existing = cursor.fetchone()
        
        if existing:
            # Update existing profile
            cursor.execute('''
                UPDATE user_education_profile
                SET level_id = ?, inferred_level = ?, document_analysis_score = ?, updated_at = CURRENT_TIMESTAMP
                WHERE user_id = ?
            ''', (level_id, inferred_level, document_score, user_id))
            profile_id = existing[0]
        else:
            # Create new profile
            cursor.execute('''
                INSERT INTO user_education_profile (user_id, level_id, inferred_level, document_analysis_score)
                VALUES (?, ?, ?, ?)
            ''', (user_id, level_id, inferred_level, document_score))
            profile_id = cursor.lastrowid
        
        conn.commit()
        conn.close()
        return profile_id
    
    def get_education_profile(self, user_id: int) -> Optional[Dict]:
        """Get user's education profile"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT profile_id, user_id, level_id, inferred_level, document_analysis_score, created_at
            FROM user_education_profile
            WHERE user_id = ?
        ''', (user_id,))
        
        result = cursor.fetchone()
        conn.close()
        
        if result:
            return {
                'profile_id': result[0],
                'user_id': result[1],
                'level_id': result[2],
                'inferred_level': result[3],
                'document_analysis_score': result[4],
                'created_at': result[5]
            }
        return None
    
    def get_education_levels(self) -> List[Dict]:
        """Get all education levels"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT level_id, level_name, description, difficulty
            FROM education_levels
            ORDER BY difficulty DESC
        ''')
        
        results = cursor.fetchall()
        conn.close()
        
        levels = []
        for row in results:
            levels.append({
                'level_id': row[0],
                'level_name': row[1],
                'description': row[2],
                'difficulty': row[3]
            })
        
        return levels
    
    def get_courses_for_level(self, level_id: int) -> List[Dict]:
        """Get all courses for a specific education level"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT course_id, course_name, course_code, level_id, description, duration_weeks
            FROM courses
            WHERE level_id = ?
            ORDER BY course_name
        ''', (level_id,))
        
        results = cursor.fetchall()
        conn.close()
        
        courses = []
        for row in results:
            courses.append({
                'course_id': row[0],
                'course_name': row[1],
                'course_code': row[2],
                'level_id': row[3],
                'description': row[4],
                'duration_weeks': row[5]
            })
        
        return courses
    
    def enroll_student_in_courses(self, user_id: int, course_ids: List[int]) -> bool:
        """Enroll user in multiple courses"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            for course_id in course_ids:
                cursor.execute('''
                    INSERT OR IGNORE INTO user_courses (user_id, course_id, status)
                    VALUES (?, ?, 'active')
                ''', (user_id, course_id))
            
            conn.commit()
            return True
        except Exception as e:
            print(f"Error enrolling student: {e}")
            conn.rollback()
            return False
        finally:
            conn.close()
    
    def get_user_courses(self, user_id: int) -> List[Dict]:
        """Get all courses user is enrolled in"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT c.course_id, c.course_name, c.course_code, c.description, 
                   uc.enrollment_date, uc.completion_percentage, uc.status
            FROM user_courses uc
            JOIN courses c ON uc.course_id = c.course_id
            WHERE uc.user_id = ?
            ORDER BY uc.enrollment_date DESC
        ''', (user_id,))
        
        results = cursor.fetchall()
        conn.close()
        
        courses = []
        for row in results:
            courses.append({
                'course_id': row[0],
                'course_name': row[1],
                'course_code': row[2],
                'description': row[3],
                'enrollment_date': row[4],
                'completion_percentage': row[5],
                'status': row[6]
            })
        
        return courses
    
    def remove_user_course(self, user_id: int, course_id: int) -> bool:
        """Remove user from a course"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                DELETE FROM user_courses
                WHERE user_id = ? AND course_id = ?
            ''', (user_id, course_id))
            
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Error removing course: {e}")
            conn.close()
            return False