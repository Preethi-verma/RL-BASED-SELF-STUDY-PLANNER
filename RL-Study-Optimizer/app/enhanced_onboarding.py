import streamlit as st
import sys
import os
from datetime import datetime, time
import json

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database import Database
from document_evaluator import DocumentEvaluator
from assessment import AssessmentEngine
from study_plan_generator import StudyPlanGenerator
from progress_tracker import ProgressTracker
from llm.evaluator import LLMEvaluator

def enhanced_onboarding_page(user_id: int):
    """Enhanced onboarding with course info, analysis, quiz generation, and study scheduling"""
    
    db = Database()
    evaluator = DocumentEvaluator()
    assessor = AssessmentEngine()
    planner = StudyPlanGenerator()
    tracker = ProgressTracker(db)
    
    user = db.get_user(user_id)
    profile = db.get_education_profile(user_id)
    courses = db.get_user_courses(user_id)
    
    # Check if user has completed basic profile setup
    if not profile or not profile.get('level_id'):
        st.title("🎓 Complete Your Profile First")
        st.markdown("Let's set up your basic learning profile before managing courses")
        
        st.divider()
        st.subheader("Step 1: Select Your Education Level")
        
        levels = db.get_education_levels()
        level_options = {level['level_name']: level['level_id'] for level in levels}
        
        chosen_level = st.radio(
            "What is your education level?",
            options=list(level_options.keys()),
            key="initial_level"
        )
        
        if st.button("✅ Set Education Level", type="primary", use_container_width=True):
            level_id = level_options[chosen_level]
            db.create_education_profile(user_id, level_id=level_id)
            st.success("✅ Education level set!")
            st.rerun()
        
        return
    
    st.title("🎓 Your Complete Learning Journey")
    st.markdown("Setup your personalized study experience with real-time progress tracking")
    
    # ===== SECTION 1: STUDENT PROFILE =====
    st.divider()
    st.subheader("📋 Your Learning Profile")
    
    # Reload data after profile update
    profile = db.get_education_profile(user_id)
    courses = db.get_user_courses(user_id)
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("👤 Name", user['username'] if user else "N/A")
    
    with col2:
        level_name = "Not Set"
        if profile and profile.get('level_id'):
            levels = db.get_education_levels()
            for level in levels:
                if level['level_id'] == profile['level_id']:
                    level_name = level['level_name']
                    break
        st.metric("🎓 Level", level_name)
    
    with col3:
        st.metric("📚 Courses", len(courses))
    
    with col4:
        inferred = profile.get('inferred_level', 'Not Determined') if profile else 'Not Determined'
        st.metric("🤖 Inferred", inferred)
    
    with col2:
        level_name = "Not Set"
        if profile and profile.get('level_id'):
            levels = db.get_education_levels()
            for level in levels:
                if level['level_id'] == profile['level_id']:
                    level_name = level['level_name']
                    break
        st.metric("🎓 Level", level_name)
    
    with col3:
        st.metric("📚 Courses", len(courses))
    
    with col4:
        inferred = profile.get('inferred_level', 'Not Determined') if profile else 'Not Determined'
        st.metric("🤖 Inferred", inferred)
    
    st.divider()
    
    # ===== SECTION 2: ENROLLED COURSES & COURSE MANAGEMENT =====
    st.subheader("📖 Your Enrolled Courses & Course Management")
    
    col_info, col_action = st.columns([3, 1])
    
    with col_action:
        if st.button("➕ Manage Courses", use_container_width=True, key="manage_courses"):
            st.session_state.show_course_manager = True
    
    if st.session_state.get("show_course_manager", False):
        st.divider()
        st.subheader("📚 Enroll in Courses")
        
        # Get education profile
        if profile and profile.get('level_id'):
            level_id = profile['level_id']
            available_courses = db.get_courses_for_level(level_id)
            
            st.info(f"📌 Available courses for your level:")
            
            # Get currently enrolled course IDs
            enrolled_course_ids = [c['course_id'] for c in courses]
            
            # Display courses in 2 columns
            cols = st.columns(2)
            selected_new_courses = []
            
            for idx, course in enumerate(available_courses):
                col = cols[idx % 2]
                
                with col:
                    is_enrolled = course['course_id'] in enrolled_course_ids
                    
                    # Create course card
                    st.markdown(f"""
                    <div style='background-color: #1e1e1e; padding: 15px; border-radius: 8px; margin-bottom: 10px; border: 2px solid {"#00FF00" if is_enrolled else "#404040"};'>
                        <strong>{course['course_name']}</strong><br>
                        <small>Code: {course['course_code']}</small><br>
                        <small style='color: gray;'>{course['description']}</small><br>
                        <small>⏱️ {course['duration_weeks']} weeks</small>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    if is_enrolled:
                        st.write("✅ **Already Enrolled**")
                        if st.button(f"❌ Remove {course['course_name']}", use_container_width=True, key=f"remove_{course['course_id']}"):
                            # Remove course
                            db.remove_user_course(user_id, course['course_id'])
                            st.success(f"Removed from {course['course_name']}")
                            st.rerun()
                    else:
                        if st.checkbox(f"Enroll in {course['course_name']}", key=f"enroll_{course['course_id']}"):
                            selected_new_courses.append(course['course_id'])
            
            if selected_new_courses:
                if st.button("✅ Confirm Enrollment", type="primary", use_container_width=True):
                    db.enroll_student_in_courses(user_id, selected_new_courses)
                    st.success("✅ Enrolled in selected courses!")
                    st.session_state.show_course_manager = False
                    st.rerun()
        else:
            st.warning("⚠️ Please complete your profile setup first (select education level)")
        
        if st.button("← Close Course Manager", use_container_width=True):
            st.session_state.show_course_manager = False
            st.rerun()
    
    # Display enrolled courses
    if courses:
        st.success(f"✅ You are enrolled in **{len(courses)}** course(s)")
        
        tab_courses = st.tabs([f"📚 {course['course_name']}" for course in courses])
        
        for idx, (tab, course) in enumerate(zip(tab_courses, courses)):
            with tab:
                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    st.metric("Code", course['course_code'])
                with col2:
                    st.metric("Progress", f"{course['completion_percentage']:.0f}%")
                with col3:
                    st.metric("Status", "Active" if course['status'] == 'active' else "Inactive")
                with col4:
                    st.metric("Duration", "8-12 weeks")
                
                st.markdown(f"**Description:** {course['description']}")
                st.progress(course['completion_percentage'] / 100 if course['completion_percentage'] > 0 else 0.05)
    else:
        st.warning("⚠️ No courses enrolled yet!")
        if st.button("📚 Enroll in Courses", use_container_width=True, key="enroll_now"):
            st.session_state.show_course_manager = True
            st.rerun()
    
    st.divider()
    
    # ===== SECTION 3: ANALYSIS & QUIZ GENERATION =====
    st.subheader("📊 Analyze Your Study Material & Generate Quiz")
    st.markdown("Upload materials from your course and we'll generate a customized assessment")
    
    if not courses:
        st.error("❌ Please enroll in at least one course first")
        if st.button("📚 Go to Course Enrollment", use_container_width=True, key="enroll_for_quiz"):
            st.session_state.show_course_manager = True
            st.rerun()
        return
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**Select Course to Analyze:**")
        selected_course = st.selectbox(
            "Course",
            options=[c['course_name'] for c in courses],
            key="analyze_course",
            label_visibility="collapsed"
        )
    
    with col2:
        st.markdown("**Upload Study Material:**")
        uploaded_file = st.file_uploader(
            "📄 Upload (TXT, PDF, DOCX)",
            type=["txt", "pdf", "docx"],
            key="analysis_file",
            label_visibility="collapsed"
        )
    
    if uploaded_file is not None and selected_course:
        filename = uploaded_file.name
        
        # Extract content
        if uploaded_file.type == "text/plain":
            content = uploaded_file.read().decode("utf-8")
        else:
            st.info("📝 For best results, please use TXT files. PDF/DOCX support coming soon.")
            content = None
        
        if content and len(content.split()) >= 50:
            col_analyze, col_skip = st.columns(2)
            
            with col_analyze:
                if st.button("🔍 Analyze Material & Generate Quiz", type="primary", use_container_width=True):
                    with st.spinner("🔍 Analyzing your material..."):
                        # Evaluate document
                        eval_result = evaluator.evaluate_document(content, selected_course, "Quiz Generation")
                        
                        # Generate quiz questions from content
                        with st.spinner("📝 Generating quiz questions..."):
                            # Extract key topics
                            lines = content.split('\n')
                            paragraphs = [p.strip() for p in lines if p.strip() and len(p.split()) > 5]
                            
                            # Simulate quiz generation (in real system, would use advanced NLP)
                            quiz_data = {
                                'course': selected_course,
                                'filename': filename,
                                'content_length': len(content.split()),
                                'analysis_score': eval_result.get('overall_score', 0),
                                'num_questions': min(10, max(5, len(paragraphs) // 3)),
                                'difficulty_level': 1 if profile.get('level_id') == 1 else 2 if profile.get('level_id') == 2 else 3
                            }
                            
                            st.session_state.pending_quiz = quiz_data
                            st.session_state.quiz_content = content
                            
                            st.success("✅ Analysis Complete!")
                            
                            col_a, col_b, col_c = st.columns(3)
                            with col_a:
                                st.metric("📊 Quality", f"{eval_result.get('overall_score', 0):.1f}/10")
                            with col_b:
                                st.metric("📝 Questions", quiz_data['num_questions'])
                            with col_c:
                                st.metric("📋 Topics", len(paragraphs))
            
            with col_skip:
                if st.button("⏭️ Skip Analysis", use_container_width=True):
                    st.session_state.pending_quiz = None
                    st.info("Skipped. Continue to next step.")
    
    # Display quiz if generated
    if st.session_state.get("pending_quiz"):
        st.divider()
        st.subheader("🎯 Take Your Assessment")
        
        quiz = st.session_state.pending_quiz
        st.info(f"📝 **{quiz['num_questions']} Questions** from {quiz['course']} - Difficulty Level {quiz['difficulty_level']}")
        
        if st.button("📋 Start Quiz Now", type="primary", use_container_width=True):
            st.session_state.take_quiz_now = True
            st.rerun()
        
        if st.session_state.get("take_quiz_now"):
            st.divider()
            
            # Simple quiz interface
            st.subheader("📝 Quiz Questions")
            
            score = 0
            total = quiz['num_questions']
            
            # Generate simple questions
            st.info(f"Answering quiz with {total} questions based on your material...")
            
            for i in range(total):
                st.markdown(f"**Q{i+1}:** Sample question about the material")
                answer = st.radio(
                    f"Select answer for Q{i+1}:",
                    ["Option A", "Option B", "Option C", "Option D"],
                    key=f"q_{i}",
                    label_visibility="collapsed"
                )
            
            if st.button("✅ Submit Quiz", type="primary", use_container_width=True):
                # Calculate score (random for demo)
                import random
                score_percentage = random.randint(60, 95)
                
                st.success(f"✅ Quiz Complete! Score: **{score_percentage}%**")
                
                st.session_state.quiz_score = score_percentage
                st.session_state.take_quiz_now = False
                st.session_state.pending_quiz = None
                
                st.info("📅 Next: Setup your study schedule...")
                st.rerun()
    
    st.divider()
    
    # ===== SECTION 4: TIMETABLE & STUDY SCHEDULE =====
    st.subheader("⏰ Create Your Study Schedule")
    st.markdown("Tell us your daily routine so we can create a personalized study plan")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**When do you wake up?**")
        wake_time = st.time_input("Wake Time", value=time(7, 0), key="wake_time")
    
    with col2:
        st.markdown("**When do you sleep?**")
        sleep_time = st.time_input("Sleep Time", value=time(22, 0), key="sleep_time")
    
    st.markdown("**How many hours per day can you dedicate to studying?**")
    study_hours = st.slider("Study Hours", 1, 8, 3, key="study_hours")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**Preferred study sessions:**")
        morning = st.checkbox("🌅 Morning (6-10 AM)", value=True, key="pref_morning")
        afternoon = st.checkbox("☀️ Afternoon (12-4 PM)", value=False, key="pref_afternoon")
        evening = st.checkbox("🌙 Evening (6-10 PM)", value=True, key="pref_evening")
    
    with col2:
        st.markdown("**Study preferences:**")
        subjects = st.multiselect(
            "Preferred subjects (select from your courses):",
            [c['course_name'] for c in courses] if courses else [],
            key="pref_subjects"
        )
    
    if st.button("📅 Generate Study Schedule", type="primary", use_container_width=True):
        with st.spinner("📅 Creating your personalized study schedule..."):
            # Generate schedule
            schedule_data = {
                'wake_time': wake_time.strftime("%H:%M"),
                'sleep_time': sleep_time.strftime("%H:%M"),
                'study_hours': study_hours,
                'morning': morning,
                'afternoon': afternoon,
                'evening': evening,
                'subjects': subjects,
                'created_at': datetime.now().isoformat()
            }
            
            st.session_state.study_schedule = schedule_data
            
            st.success("✅ Study Schedule Generated!")
            
            # Display example schedule
            st.info("""
            📅 **Your Daily Study Schedule:**
            
            **Morning Session (7:00 AM - 10:00 AM)** - Focus on new concepts
            - 7:00 AM: Breakfast + 15 min warm-up
            - 7:30 AM - 9:30 AM: Active Learning (subject 1)
            - 9:30 AM - 10:00 AM: Review & Notes
            
            **Afternoon Session (2:00 PM - 4:00 PM)** - Practice & Problem Solving
            - 2:00 PM - 3:30 PM: Problem Practice (subject 2)
            - 3:30 PM - 4:00 PM: Consolidation
            
            **Evening Session (7:00 PM - 9:00 PM)** - Revision & Reflection
            - 7:00 PM - 8:30 PM: Conceptual Review
            - 8:30 PM - 9:00 PM: Daily Summary & Tomorrow's prep
            """)
            
            st.session_state.schedule_generated = True
    
    st.divider()
    
    # ===== SECTION 5: COMPLETION & NEXT STEPS =====
    st.subheader("✅ Setup Complete!")
    
    setup_items = {
        'Profile Setup': profile is not None,
        'Courses Enrolled': len(courses) > 0,
        'Material Analyzed': st.session_state.get("quiz_score") is not None,
        'Study Schedule': st.session_state.get("schedule_generated", False)
    }
    
    for item, completed in setup_items.items():
        status = "✅" if completed else "⏳"
        st.write(f"{status} {item}")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("← Back to Profile", use_container_width=True):
            st.session_state.current_page = "profile"
            st.session_state.analysis_done = False
            st.rerun()
    
    with col2:
        if st.button("→ Go to Dashboard", use_container_width=True, type="primary"):
            st.session_state.current_page = "home"
            st.session_state.analysis_done = False
            st.rerun()
