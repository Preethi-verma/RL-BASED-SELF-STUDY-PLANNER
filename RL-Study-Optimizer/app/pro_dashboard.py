import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime, timedelta
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database import Database
from assessment import AssessmentEngine
from study_plan_generator import StudyPlanGenerator
from progress_tracker import ProgressTracker
from feedback_system import FeedbackSystem
from llm.evaluator import LLMEvaluator
from graders.composite_grader import CompositeGrader
from document_upload_page import document_upload_page
from onboarding_page import onboarding_page, complete_registration_with_onboarding, onboarding_for_existing_user_page
from enhanced_onboarding import enhanced_onboarding_page
from comprehensive_onboarding import comprehensive_onboarding
from student_profile_page import student_profile_page

# ===== PAGE CONFIG =====
st.set_page_config(
    page_title="Adaptive Learning System",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ===== INITIALIZE SYSTEMS =====
@st.cache_resource
def init_systems():
    """Initialize all backend systems"""
    db = Database()
    assessor = AssessmentEngine()
    planner = StudyPlanGenerator()
    tracker = ProgressTracker(db)
    feedback_sys = FeedbackSystem(db)
    evaluator = LLMEvaluator(demo_mode=True)
    grader = CompositeGrader()
    
    return db, assessor, planner, tracker, feedback_sys, evaluator, grader

db, assessor, planner, tracker, feedback_sys, evaluator, grader = init_systems()

# ===== SESSION STATE =====
if "user_id" not in st.session_state:
    st.session_state.user_id = None
if "username" not in st.session_state:
    st.session_state.username = None
if "current_page" not in st.session_state:
    st.session_state.current_page = "login"
if "assessment_in_progress" not in st.session_state:
    st.session_state.assessment_in_progress = False

# Onboarding session state
if "show_onboarding" not in st.session_state:
    st.session_state.show_onboarding = False
if "analysis_done" not in st.session_state:
    st.session_state.analysis_done = False
if "temp_username" not in st.session_state:
    st.session_state.temp_username = ""
if "temp_email" not in st.session_state:
    st.session_state.temp_email = ""
if "temp_password" not in st.session_state:
    st.session_state.temp_password = ""
if "inferred_level" not in st.session_state:
    st.session_state.inferred_level = None
if "document_score" not in st.session_state:
    st.session_state.document_score = None
if "chosen_level_id" not in st.session_state:
    st.session_state.chosen_level_id = None
if "chosen_level_name" not in st.session_state:
    st.session_state.chosen_level_name = None
if "selected_course_ids" not in st.session_state:
    st.session_state.selected_course_ids = []
if "ready_for_registration" not in st.session_state:
    st.session_state.ready_for_registration = False

# Enhanced onboarding session state
if "pending_quiz" not in st.session_state:
    st.session_state.pending_quiz = None
if "quiz_score" not in st.session_state:
    st.session_state.quiz_score = None
if "schedule_generated" not in st.session_state:
    st.session_state.schedule_generated = False
if "take_quiz_now" not in st.session_state:
    st.session_state.take_quiz_now = False
if "study_schedule" not in st.session_state:
    st.session_state.study_schedule = None
if "quiz_content" not in st.session_state:
    st.session_state.quiz_content = None
if "show_course_manager" not in st.session_state:
    st.session_state.show_course_manager = False

# Comprehensive onboarding session state
if "onboard_step" not in st.session_state:
    st.session_state.onboard_step = 1
if "selected_level" not in st.session_state:
    st.session_state.selected_level = None
if "selected_level_id" not in st.session_state:
    st.session_state.selected_level_id = None
if "selected_stream" not in st.session_state:
    st.session_state.selected_stream = None
if "enrolled_courses" not in st.session_state:
    st.session_state.enrolled_courses = []
if "onboarding_complete" not in st.session_state:
    st.session_state.onboarding_complete = False
if "material_content" not in st.session_state:
    st.session_state.material_content = None
if "material_course" not in st.session_state:
    st.session_state.material_course = None
if "analysis_score" not in st.session_state:
    st.session_state.analysis_score = None

# ===== AUTHENTICATION =====
def register_user(username, email, password, confirm_pwd):
    """Register a new user"""
    if not username or not email or not password:
        return False, "❌ All fields required"
    if password != confirm_pwd:
        return False, "❌ Passwords don't match"
    if len(password) < 6:
        return False, "❌ Password must be 6+ characters"
    if "@" not in email:
        return False, "❌ Invalid email format"
    
    success = db.register_user(username, email, password)
    if success:
        return True, "✅ Account created! Please login."
    else:
        return False, "❌ Username or email already exists"

def verify_login(username, password):
    """Verify user credentials"""
    if not username or not password:
        return None, "❌ Please enter credentials"
    
    user_id = db.verify_user(username, password)
    if user_id:
        return user_id, "✅ Login successful"
    else:
        return None, "❌ Invalid credentials"

# ===== LOGIN PAGE =====
def login_page():
    """Professional login page"""
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.markdown("<h1 style='text-align: center;'>🧠 Adaptive Learning System</h1>", unsafe_allow_html=True)
        st.markdown("<h4 style='text-align: center; color: gray;'>Personalized Education with RL + LLM</h4>", unsafe_allow_html=True)
        st.divider()
        
        tab1, tab2 = st.tabs(["🔐 Login", "📝 Register"])
        
        with tab1:
            st.subheader("Welcome Back 👋")
            
            username = st.text_input("👤 Username:", key="login_user")
            password = st.text_input("🔑 Password:", type="password", key="login_pass")
            
            col_login, col_demo = st.columns(2)
            
            with col_login:
                if st.button("🔓 Login", use_container_width=True, type="primary"):
                    user_id, msg = verify_login(username, password)
                    if user_id:
                        st.session_state.user_id = user_id
                        st.session_state.username = username
                        st.session_state.current_page = "home"
                        st.success(msg)
                        st.rerun()
                    else:
                        st.error(msg)
            
            with col_demo:
                if st.button("🎯 Demo Login", use_container_width=True):
                    try:
                        db.register_user("demo_user", "demo@example.com", "demo123")
                    except:
                        pass
                    
                    user_id = db.verify_user("demo_user", "demo123")
                    if user_id:
                        st.session_state.user_id = user_id
                        st.session_state.username = "demo_user"
                        st.session_state.current_page = "home"
                        st.success("✅ Demo login successful!")
                        st.rerun()
        
        with tab2:
            st.subheader("Create Account 📝")
            st.markdown("Complete onboarding to set up your learning profile")
            
            # Check if showing onboarding
            if st.session_state.get("show_onboarding", False):
                # Show onboarding page
                st.info(f"Setting up account for: **{st.session_state.temp_username}**")
                onboarding_page()
            else:
                # Show simple form to start onboarding
                st.markdown("**Step 1: Start Your Personalized Setup**")
                
                new_user = st.text_input("👤 Username:", key="reg_user", value=st.session_state.get("temp_username", ""))
                new_email = st.text_input("📧 Email:", key="reg_email", value=st.session_state.get("temp_email", "")) 
                new_pwd = st.text_input("🔑 Password:", type="password", key="reg_pwd", value=st.session_state.get("temp_password", ""))
                confirm_pwd = st.text_input("🔑 Confirm Password:", type="password", key="confirm_pwd")
                
                col1, col2 = st.columns(2)
                
                with col1:
                    if st.button("← Back to Login", use_container_width=True):
                        st.session_state.show_onboarding = False
                        st.session_state.temp_username = ""
                        st.session_state.temp_email = ""
                        st.session_state.temp_password = ""
                        st.rerun()
                
                with col2:
                    if st.button("Continue to Setup →", use_container_width=True, type="primary"):
                        # Validate input
                        msg = ""
                        if not new_user or not new_email or not new_pwd:
                            msg = "❌ All fields required"
                        elif new_pwd != confirm_pwd:
                            msg = "❌ Passwords don't match"
                        elif len(new_pwd) < 6:
                            msg = "❌ Password must be 6+ characters"
                        elif "@" not in new_email:
                            msg = "❌ Invalid email format"
                        
                        if msg:
                            st.error(msg)
                        else:
                            # Store credentials in session state BEFORE showing onboarding
                            st.session_state.temp_username = new_user
                            st.session_state.temp_email = new_email
                            st.session_state.temp_password = new_pwd
                            
                            # Check if user already exists
                            user_exists = False
                            try:
                                if db.verify_user(new_user, new_pwd):
                                    user_exists = True
                            except:
                                user_exists = False
                            
                            if user_exists:
                                st.error("❌ Username already exists")
                            else:
                                st.session_state.show_onboarding = True
                                st.rerun()
                
                # After onboarding is complete
                if st.session_state.get("ready_for_registration", False):
                    st.divider()
                    st.success("✅ Configuration Complete!")
                    
                    if st.button("🎯 Create Account & Start Learning", use_container_width=True, type="primary"):
                        # Complete registration with onboarding data
                        temp_user = st.session_state.get("temp_username", "")
                        temp_email = st.session_state.get("temp_email", "")
                        temp_pwd = st.session_state.get("temp_password", "")
                        
                        success, user_id = complete_registration_with_onboarding(
                            None,
                            temp_user,
                            temp_email,
                            temp_pwd
                        )
                        
                        if success:
                            st.session_state.user_id = user_id
                            st.session_state.username = new_user
                            st.session_state.current_page = "home"
                            st.session_state.show_onboarding = False
                            st.session_state.ready_for_registration = False
                            st.success("✅ Account created successfully!")
                            st.rerun()
                        else:
                            st.error("❌ Failed to create account")

# ===== MAIN DASHBOARD =====
def dashboard_page():
    """Main dashboard with navigation"""
    user_id = st.session_state.user_id
    
    # Sidebar
    with st.sidebar:
        st.markdown("### 📚 Navigation")
        
        col1, col2 = st.columns([3, 1])
        with col1:
            st.markdown(f"**👤 {st.session_state.username}**")
        with col2:
            if st.button("🚪", help="Logout"):
                st.session_state.user_id = None
                st.session_state.username = None
                st.session_state.current_page = "login"
                st.rerun()
        
        st.divider()
        
        if st.button("🏠 Home", use_container_width=True):
            st.session_state.current_page = "home"
            st.rerun()
        
        if st.button("👤 My Profile", use_container_width=True):
            st.session_state.current_page = "profile"
            st.rerun()
        
        if st.button("🎓 Complete Onboarding", use_container_width=True):
            st.session_state.onboard_step = 1
            st.session_state.current_page = "comprehensive_onboarding"
            st.rerun()
        
        if st.button("📝 Assessment Test", use_container_width=True):
            st.session_state.current_page = "assessment"
            st.rerun()
        
        if st.button("📚 Study Plans", use_container_width=True):
            st.session_state.current_page = "study_plans"
            st.rerun()
        
        if st.button("� Upload Materials", use_container_width=True):
            st.session_state.current_page = "documents"
            st.rerun()
        
        if st.button("�📊 Progress", use_container_width=True):
            st.session_state.current_page = "progress"
            st.rerun()
        
        if st.button("💡 Feedback", use_container_width=True):
            st.session_state.current_page = "feedback"
            st.rerun()
        
        if st.button("⚙️ Settings", use_container_width=True):
            st.session_state.current_page = "settings"
            st.rerun()
        
        st.divider()
        st.caption("v1.0 | Made with ❤️")
    
    # Route to pages
    if st.session_state.current_page == "home":
        home_page(user_id)
    elif st.session_state.current_page == "profile":
        student_profile_page(user_id)
    elif st.session_state.current_page == "comprehensive_onboarding":
        comprehensive_onboarding(user_id)
    elif st.session_state.current_page == "onboarding":
        enhanced_onboarding_page(user_id)
    elif st.session_state.current_page == "assessment":
        assessment_page(user_id)
    elif st.session_state.current_page == "study_plans":
        study_plans_page(user_id)
    elif st.session_state.current_page == "documents":
        document_upload_page(user_id)
    elif st.session_state.current_page == "progress":
        progress_page(user_id)
    elif st.session_state.current_page == "feedback":
        feedback_page(user_id)
    elif st.session_state.current_page == "settings":
        settings_page(user_id)
    else:
        home_page(user_id)

def home_page(user_id):
    """Home page with real data"""
    user = db.get_user(user_id)
    st.markdown("<h1 style='text-align: center;'>🏠 Welcome to Your Learning Dashboard</h1>", unsafe_allow_html=True)
    st.markdown(f"<h3 style='text-align: center;'>Hello, {user['username']}! 👋</h3>", unsafe_allow_html=True)
    st.divider()
    
    # Get real data from database
    assessments = db.get_user_assessments(user_id)
    
    # Calculate metrics
    if assessments:
        scores = [a['score'] for a in assessments]
        avg_score = sum(scores) / len(scores)
        latest_score = scores[0]
        best_score = max(scores)
        improvement = latest_score - scores[-1] if len(scores) > 1 else 0
    else:
        avg_score = latest_score = best_score = improvement = 0
    
    # Metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("📊 Average Score", f"{avg_score:.1f}%", f"{improvement:+.1f}%")
    with col2:
        st.metric("🎯 Latest Score", f"{latest_score:.1f}%")
    with col3:
        st.metric("🏆 Best Score", f"{best_score:.1f}%")
    with col4:
        st.metric("📈 Tests Taken", len(assessments))
    
    st.divider()
    
    # Recent activity
    col1, col2 = st.columns([1.5, 1])
    
    with col1:
        st.subheader("📜 Recent Assessments")
        if assessments:
            df_data = []
            for a in assessments[:5]:
                df_data.append({
                    '📌 Subject': a['subject'],
                    '⭐ Score': f"{a['score']:.1f}%",
                    '✓ Correct': f"{a['correct_answers']}/{a['total_questions']}",
                    '⏱️ Date': a['created_at'][:10]
                })
            st.dataframe(pd.DataFrame(df_data), use_container_width=True, hide_index=True)
        else:
            st.info("📭 No assessments yet. Take your first test!")
    
    with col2:
        st.subheader("⚡ Quick Actions")
        
        if st.button("📝 New Assessment", use_container_width=True, type="primary"):
            st.session_state.current_page = "assessment"
            st.rerun()
        
        if st.button("📚 Study Plan", use_container_width=True):
            st.session_state.current_page = "study_plans"
            st.rerun()
        
        if st.button("📊 Progress", use_container_width=True):
            st.session_state.current_page = "progress"
            st.rerun()
        
        if st.button("💡 Feedback", use_container_width=True):
            st.session_state.current_page = "feedback"
            st.rerun()

def assessment_page(user_id):
    """Assessment page with real functionality"""
    st.title("📝 Assessment Test")
    
    col1, col2 = st.columns(2)
    
    with col1:
        subject = st.selectbox("📚 Subject:", ["Math", "Physics", "Chemistry", "Biology", "Programming"], key="assess_subj")
    
    with col2:
        difficulty = st.selectbox("⚡ Difficulty:", ["Level 1", "Level 2"], key="assess_diff")
    
    st.divider()
    
    if st.button("🚀 Start Assessment", type="primary", use_container_width=True):
        questions = assessor.get_assessment(subject, difficulty)
        if questions:
            st.session_state.assess_questions = questions
            st.session_state.assess_subject = subject
            st.session_state.assess_difficulty = difficulty
            st.session_state.assess_answers = [None] * len(questions)
            st.session_state.assess_start_time = datetime.now()
            st.session_state.assessment_in_progress = True
            st.rerun()
    
    # Show assessment if in progress
    if st.session_state.assessment_in_progress and "assess_questions" in st.session_state:
        questions = st.session_state.assess_questions
        answers = st.session_state.assess_answers
        
        st.subheader(f"📖 {st.session_state.assess_subject} - {st.session_state.assess_difficulty}")
        
        progress = sum(1 for a in answers if a is not None) / len(answers)
        st.progress(progress, f"Progress: {sum(1 for a in answers if a is not None)}/{len(answers)}")
        
        # Questions
        for idx, question in enumerate(questions):
            st.write(f"### Question {idx + 1}/{len(questions)}")
            st.write(f"**{question['question']}**")
            
            selected = st.radio("Select answer:", question['options'], key=f"q_{idx}", label_visibility="collapsed")
            
            if selected:
                answers[idx] = question['options'].index(selected)
            
            st.divider()
        
        st.session_state.assess_answers = answers
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("✅ Submit", type="primary", use_container_width=True):
                # Score
                percentage, correct, total = assessor.score_assessment(questions, answers)
                
                #Feedback
                fb_text, fb_recs = assessor.generate_feedback(st.session_state.assess_subject, percentage, correct, total)
                
                # Save
                time_taken = int((datetime.now() - st.session_state.assess_start_time).total_seconds() / 60)
                assess_id = db.save_assessment(
                    user_id, st.session_state.assess_difficulty, st.session_state.assess_subject,
                    percentage, total, correct, time_taken
                )
                
                # Feedback
                db.save_feedback(user_id, assess_id, fb_text, fb_recs)
                
                # Study plan
                diff_level = 1 if "Level 1" in st.session_state.assess_difficulty else 2
                plan = planner.generate_plan(st.session_state.assess_subject, diff_level, percentage)
                if plan:
                    db.create_study_plan(user_id, plan['subject'], plan['difficulty_level'], int(plan['estimated_duration_weeks'] * 7))
                
                # Clear
                st.session_state.assessment_in_progress = False
                
                # Results
                st.divider()
                st.subheader("🎉 Complete!")
                
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("🎯 Score", f"{percentage:.1f}%")
                with col2:
                    st.metric("✓ Correct", f"{correct}/{total}")
                with col3:
                    st.metric("⏱️ Time", f"{time_taken} min")
                
                st.divider()
                st.subheader("📋 Feedback")
                st.success(fb_text)
                
                st.subheader("💡 Recommendations")
                st.info(fb_recs)
        
        with col2:
            if st.button("❌ Cancel", use_container_width=True):
                st.session_state.assessment_in_progress = False
                st.rerun()

def study_plans_page(user_id):
    """Study plans page"""
    st.title("📚 Study Plans")
    
    col1, col2 = st.columns(2)
    
    with col1:
        subject = st.selectbox("📌 Subject:", ["Math", "Physics", "Chemistry", "Biology", "Programming"], key="plan_subj")
    
    with col2:
        difficulty = st.radio("⚡ Difficulty:", [1, 2], horizontal=True, label_visibility="collapsed")
    
    st.divider()
    
    assessments = db.get_user_assessments(user_id, subject)
    
    if assessments:
        latest_score = assessments[0]['score']
        
        if st.button("🔄 Generate Plan", use_container_width=True):
            plan = planner.generate_plan(subject, difficulty, latest_score)
            st.session_state.current_plan = plan
    else:
        st.warning("⚠️ Take an assessment first!")
        if st.button("📝 Take Assessment"):
            st.session_state.current_page = "assessment"
            st.rerun()
        return
    
    if "current_plan" in st.session_state:
        plan = st.session_state.current_plan
        
        st.subheader(f"📖 {plan['subject']} Study Plan")
        
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("🎯 Score", f"{plan['performance_score']:.1f}%")
        with col2:
            st.metric("💪 Intensity", plan['study_intensity'])
        with col3:
            st.metric("⏲️ Hours/Day", plan['daily_study_hours'])
        with col4:
            st.metric("📅 Duration", f"{plan['estimated_duration_weeks']:.1f}w")
        
        st.divider()
        
        # Schedule
        st.subheader("📅 Weekly Schedule")
        schedule = planner.get_daily_schedule(plan)
        df_schedule = []
        for item in schedule:
            df_schedule.append({'📆 Day': item['day'], '📚 Topic': item['topic'], '⏱️ Hrs': item['duration_hours'], '🎓 Type': item['study_type']})
        st.dataframe(pd.DataFrame(df_schedule), use_container_width=True, hide_index=True)
        
        st.divider()
        st.subheader("📖 Topics")
        for i, topic in enumerate(plan['topics'], 1):
            with st.expander(f"📌 {i}. {topic['name']} ({topic['duration_hours']}h)"):
                st.write(f"📝 {topic['description']}")
                st.write(f"⭐ Priority: {topic['priority']}")

def progress_page(user_id):
    """Progress tracking"""
    st.title("📊 Progress Tracking")
    
    subject = st.selectbox("📚 Subject:", ["Math", "Physics", "Chemistry", "Biology", "Programming"], key="prog_subj")
    st.divider()
    
    metrics = tracker.calculate_progress_metrics(user_id, subject)
    
    if metrics['total_assessments'] > 0:
        col1, col2, col3, col4, col5 = st.columns(5)
        with col1:
            st.metric("📈 Average", f"{metrics['average_score']:.1f}%")
        with col2:
            st.metric("🎯 Latest", f"{metrics['latest_score']:.1f}%")
        with col3:
            st.metric("📊 Change", f"{metrics['improvement']:+.1f}%")
        with col4:
            st.metric("🏆 Best", f"{metrics['best_score']:.1f}%")
        with col5:
            st.metric("📋 Tests", metrics['total_assessments'])
        
        st.divider()
        
        report = tracker.generate_progress_report(user_id, subject)
        st.subheader("📋 Report")
        st.info(f"**Level:** {report['current_level']}\n{report['recommendation']}")
        
        st.divider()
        st.subheader("📈 Trend")
        assessments = db.get_user_assessments(user_id, subject)
        if assessments:
            scores = [a['score'] for a in assessments[::-1]]
            fig, ax = plt.subplots(figsize=(10, 4))
            ax.plot(range(len(scores)), scores, marker='o', linewidth=2.5, color='#667eea', markersize=8)
            ax.fill_between(range(len(scores)), scores, alpha=0.3, color='#667eea')
            ax.set_ylabel("Score (%)", fontsize=11)
            ax.grid(True, alpha=0.3)
            ax.set_ylim(0, 100)
            st.pyplot(fig)
            
            df_assess = []
            for a in assessments:
                df_assess.append({'⭐ Score': f"{a['score']:.1f}%", '✓ Correct': f"{a['correct_answers']}/{a['total_questions']}", '📅 Date': a['created_at'][:10]})
            st.dataframe(pd.DataFrame(df_assess), use_container_width=True, hide_index=True)
    else:
        st.info("📭 No data yet. Take an assessment!")

def feedback_page(user_id):
    """Feedback page"""
    st.title("💡 Feedback & Insights")
    
    subject = st.selectbox("📚 Subject:", ["Math", "Physics", "Chemistry", "Biology", "Programming"], key="fb_subj")
    st.divider()
    
    assessments = db.get_user_assessments(user_id, subject)
    
    if assessments:
        latest = assessments[0]
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("⭐ Score", f"{latest['score']:.1f}%")
        with col2:
            st.metric("✓ Correct", f"{latest['correct_answers']}/{latest['total_questions']}")
        with col3:
            st.metric("⏱️ Time", f"{latest['time_taken']} min")
        with col4:
            st.metric("📅 Date", latest['created_at'][:10])
        
        st.divider()
        
        fb = db.get_feedback(user_id, latest['assessment_id'])
        if fb:
            st.subheader("📝 Feedback")
            st.success(fb['feedback'])
            
            st.subheader("💡 Recommendations")
            st.info(fb['recommendations'])
        
        st.divider()
        recent_scores = [a['score'] for a in assessments[:5]]
        suggestions = feedback_sys.get_adaptive_suggestions(user_id, subject, recent_scores)
        
        st.subheader("🎯 Suggestions")
        st.write(f"**Status:** {suggestions['current_status']}")
        
        col1, col2 = st.columns(2)
        with col1:
            st.write("**📚 Tips:**")
            for tip in suggestions['personalized_tips']:
                st.write(f"• {tip}")
        
        with col2:
            st.write("**⏰ Schedule:**")
            st.warning(suggestions['study_schedule_suggestion'])
    else:
        st.info("📭 No feedback yet. Take an assessment!")

def settings_page(user_id):
    """Settings page"""
    st.title("⚙️ Settings")
    
    user = db.get_user(user_id)
    st.subheader("👤 Account")
    st.write(f"**Username:** {user['username']}")
    st.write(f"**Email:** {user['email']}")
    st.write(f"**Member Since:** {user['created_at'][:10]}")
    
    st.divider()
    st.subheader("🎨 Preferences")
    col1, col2 = st.columns(2)
    with col1:
        st.selectbox("🌙 Theme:", ["Light", "Dark"])
        st.checkbox("🔔 Notifications", value=True)
    with col2:
        st.selectbox("🌐 Language:", ["English", "Spanish", "French"])
        st.checkbox("⏰ Daily Reminder", value=True)
    
    if st.button("💾 Save", use_container_width=True, type="primary"):
        st.success("✅ Saved!")

# ===== MAIN =====
def main():
    if st.session_state.user_id:
        dashboard_page()
    else:
        login_page()

if __name__ == "__main__":
    main()
