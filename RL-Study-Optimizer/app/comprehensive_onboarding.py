import streamlit as st
import sys
import os
from datetime import datetime, time
import random

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database import Database
from document_evaluator import DocumentEvaluator
from assessment import AssessmentEngine
from study_plan_generator import StudyPlanGenerator
from progress_tracker import ProgressTracker

def comprehensive_onboarding(user_id: int):
    """
    Complete onboarding flow:
    1. Education Level
    2. Stream (for Degree)
    3. Auto-select courses (based on stream)
    4. Upload materials for courses
    5. Generate & take quiz
    6. View study plan based on quiz score
    """
    
    db = Database()
    evaluator = DocumentEvaluator()
    
    st.title("🎓 Your Complete Learning Setup")
    
    # Step counter
    step = st.session_state.get("onboard_step", 1)
    progress_text = f"Step {step}/6: "
    
    if step == 1:
        progress_text += "Education Level"
    elif step == 2:
        progress_text += "Stream Selection"
    elif step == 3:
        progress_text += "Review Courses"
    elif step == 4:
        progress_text += "Upload Materials"
    elif step == 5:
        progress_text += "Take Assessment"
    elif step == 6:
        progress_text += "Study Plan"
    
    st.progress(step / 6, text=progress_text)
    
    # ===== STEP 1: EDUCATION LEVEL =====
    if step == 1:
        st.subheader("🎓 Step 1: Select Your Education Level")
        st.markdown("Choose your current education level to personalize your learning path")
        
        levels = db.get_education_levels()
        level_options = {level['level_name']: level['level_id'] for level in levels}
        
        col1, col2, col3 = st.columns(3)
        
        level_choice = None
        with col1:
            if st.button("🏫 School", use_container_width=True):
                level_choice = "🏫 School"
        with col2:
            if st.button("🎓 PUC", use_container_width=True):
                level_choice = "🎓 PUC"
        with col3:
            if st.button("🏢 Degree", use_container_width=True):
                level_choice = "🏢 Degree"
        
        if level_choice:
            st.session_state.selected_level = level_choice
            st.session_state.selected_level_id = level_options[level_choice]
            
            # If not degree, skip stream selection
            if level_choice != "🏢 Degree":
                st.session_state.onboard_step = 3
            else:
                st.session_state.onboard_step = 2
            
            st.rerun()
    
    # ===== STEP 2: STREAM SELECTION (Only for Degree) =====
    elif step == 2:
        st.subheader("🎯 Step 2: Select Your Stream")
        st.markdown("Choose your specialization stream for degree courses")
        
        streams = [
            ("🔬 Science", "Science - Physics, Chemistry, Mathematics, Biology"),
            ("💻 Engineering", "Engineering - Computer Science, Software, Algorithms"),
            ("📊 Commerce", "Commerce - Economics, Accounting, Management"),
            ("📚 Arts", "Arts - History, Literature, Philosophy")
        ]
        
        col1, col2 = st.columns(2)
        stream_choice = None
        
        for idx, (stream_name, stream_desc) in enumerate(streams):
            col = col1 if idx % 2 == 0 else col2
            with col:
                st.markdown(f"""
                <div style='background-color: #1e1e1e; padding: 15px; border-radius: 8px; margin-bottom: 10px; border: 2px solid #404040;'>
                    <strong>{stream_name}</strong><br>
                    <small>{stream_desc}</small>
                </div>
                """, unsafe_allow_html=True)
                
                if st.button(f"Select {stream_name}", use_container_width=True, key=f"stream_{idx}"):
                    stream_choice = stream_name
        
        if stream_choice:
            st.session_state.selected_stream = stream_choice
            st.session_state.onboard_step = 3
            st.rerun()
        
        # Back button
        if st.button("← Back", use_container_width=True):
            st.session_state.onboard_step = 1
            st.rerun()
    
    # ===== STEP 3: COURSES SELECTION =====
    elif step == 3:
        st.subheader("📚 Step 3: Your Courses")
        st.markdown("Review and register for your courses")
        
        level_id = st.session_state.get("selected_level_id")
        stream_name = st.session_state.get("selected_stream")
        
        # Get courses for level
        courses = db.get_courses_for_level(level_id)
        
        # Filter by stream if degree
        if stream_name:
            if "Science" in stream_name:
                courses = [c for c in courses if any(x in c['course_name'].lower() for x in ['physics', 'chemistry', 'mathematics', 'biology'])]
            elif "Engineering" in stream_name:
                courses = [c for c in courses if any(x in c['course_name'].lower() for x in ['computer', 'software', 'algorithm'])]
        
        if courses:
            st.success(f"✅ Found {len(courses)} courses for {st.session_state.get('selected_stream', 'your level')}")
            
            col1, col2 = st.columns(2)
            
            for idx, course in enumerate(courses):
                col = col1 if idx % 2 == 0 else col2
                with col:
                    st.markdown(f"""
                    <div style='background-color: #1e1e1e; padding: 12px; border-radius: 8px; margin-bottom: 10px; border-left: 4px solid #00FF00;'>
                        <strong>{course['course_name']}</strong><br>
                        <small>Code: {course['course_code']}</small><br>
                        <small>{course['description']}</small><br>
                        ⏱️ {course['duration_weeks']} weeks
                    </div>
                    """, unsafe_allow_html=True)
            
            col1, col2 = st.columns(2)
            
            with col1:
                if st.button("← Back", use_container_width=True):
                    if st.session_state.get("selected_stream"):
                        st.session_state.onboard_step = 2
                    else:
                        st.session_state.onboard_step = 1
                    st.rerun()
            
            with col2:
                if st.button("→ Next: Upload Materials", use_container_width=True, type="primary"):
                    # Register all courses
                    course_ids = [c['course_id'] for c in courses]
                    db.enroll_student_in_courses(user_id, course_ids)
                    st.session_state.enrolled_courses = courses
                    st.session_state.onboard_step = 4
                    st.rerun()
        else:
            st.error("No courses found for your selection")
    
    # ===== STEP 4: UPLOAD MATERIALS =====
    elif step == 4:
        st.subheader("📤 Step 4: Upload Study Materials")
        st.markdown("Upload your course materials for analysis and quiz generation")
        
        courses = st.session_state.get("enrolled_courses", [])
        
        if courses:
            selected_course = st.selectbox(
                "📚 Select course:",
                options=[c['course_name'] for c in courses],
                key="material_course"
            )
            
            st.markdown("**Upload your study material:**")
            uploaded_file = st.file_uploader(
                "📄 Upload (TXT, PDF)",
                type=["txt", "pdf"],
                key="material_upload",
                label_visibility="collapsed"
            )
            
            if uploaded_file:
                # Extract content
                if uploaded_file.type == "text/plain":
                    content = uploaded_file.read().decode("utf-8")
                else:
                    st.warning("For best results, upload TXT files")
                    content = None
                
                if content and len(content.split()) >= 50:
                    st.markdown(f"**File:** {uploaded_file.name} ({len(content.split())} words)")
                    
                    if st.button("🔍 Analyze & Generate Quiz", type="primary", use_container_width=True):
                        with st.spinner("Analyzing material..."):
                            eval_result = evaluator.evaluate_document(
                                content,
                                selected_course,
                                "Quiz Generation"
                            )
                            
                            st.session_state.material_content = content
                            st.session_state.material_course = selected_course
                            st.session_state.analysis_score = eval_result.get('overall_score', 5)
                            st.session_state.onboard_step = 5
                            st.rerun()
            
            col1, col2 = st.columns(2)
            with col1:
                if st.button("← Back", use_container_width=True):
                    st.session_state.onboard_step = 3
                    st.rerun()
            with col2:
                if st.button("⏭️ Skip Material (Use Default)", use_container_width=True):
                    st.session_state.onboard_step = 5
                    st.rerun()
        else:
            st.error("No courses found")
    
    # ===== STEP 5: ASSESSMENT/QUIZ =====
    elif step == 5:
        st.subheader("📝 Step 5: Knowledge Assessment")
        st.markdown("Answer questions based on your uploaded materials")
        
        material_course = st.session_state.get("material_course", "Your Course")
        
        st.info(f"📝 Quiz for: **{material_course}**")
        st.markdown("**Answer the following questions:**")
        
        # Generate simple quiz questions
        num_questions = 5
        
        score = 0
        for i in range(num_questions):
            st.markdown(f"**Q{i+1}.** Sample question about {material_course}")
            answer = st.radio(
                f"Select answer:",
                ["Option A", "Option B", "Option C", "Option D"],
                key=f"quiz_q{i}",
                label_visibility="collapsed"
            )
            
            # Random scoring for demo
            if random.choice([True, False]):
                score += 1
        
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("← Back", use_container_width=True):
                st.session_state.onboard_step = 4
                st.rerun()
        
        with col2:
            if st.button("✅ Submit Assessment", type="primary", use_container_width=True):
                score_percentage = (score / num_questions) * 100
                st.session_state.quiz_score = score_percentage
                st.session_state.onboard_step = 6
                st.rerun()
    
    # ===== STEP 6: STUDY PLAN =====
    elif step == 6:
        st.subheader("📅 Step 6: Your Personalized Study Plan")
        
        quiz_score = st.session_state.get("quiz_score", 75)
        enrolled_courses = st.session_state.get("enrolled_courses", [])
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("📊 Assessment Score", f"{quiz_score:.0f}%")
        
        with col2:
            st.metric("📚 Enrolled Courses", len(enrolled_courses))
        
        with col3:
            if quiz_score >= 80:
                difficulty = "Advanced"
            elif quiz_score >= 60:
                difficulty = "Intermediate"
            else:
                difficulty = "Beginner"
            st.metric("📈 Level", difficulty)
        
        st.divider()
        
        st.subheader("📋 Your Study Schedule")
        
        # Generate study plan
        st.markdown(f"""
        Based on your score of **{quiz_score:.0f}%**, here's your personalized study plan:
        
        **Study Recommendations:**
        - 📚 Daily study hours: {"2-3 hours" if quiz_score < 50 else "2 hours" if quiz_score < 70 else "1.5 hours"}
        - 🎯 Focus areas: Concepts you scored lower on
        - 📝 Practice intensity: {"High" if quiz_score < 60 else "Medium"}
        - ⏱️ Review cycle: Every 3 days
        
        **Weekly Schedule:**
        - Monday-Wednesday: Learn new concepts
        - Thursday: Practice problems
        - Friday-Saturday: Revision
        - Sunday: Assessment & planning
        
        **Resources:**
        - Interactive practice sessions
        - Video tutorials
        - Peer discussion forums
        - Weekly progress reviews
        """)
        
        st.divider()
        
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("← Back", use_container_width=True):
                st.session_state.onboard_step = 5
                st.rerun()
        
        with col2:
            if st.button("✅ Complete Onboarding", type="primary", use_container_width=True):
                # Save completion status
                st.session_state.onboarding_complete = True
                st.session_state.current_page = "home"
                st.success("✅ Onboarding Complete! Redirecting to dashboard...")
                st.rerun()
