import streamlit as st
import sys
import os
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database import Database
from document_evaluator import DocumentEvaluator
from llm.evaluator import LLMEvaluator

def onboarding_page():
    """Enhanced onboarding page with document analysis and course selection"""
    
    db = Database()
    evaluator = DocumentEvaluator()
    llm = LLMEvaluator(demo_mode=True)
    
    st.title("🎓 Welcome to Adaptive Learning System")
    st.markdown("Let's personalize your learning experience")
    
    st.divider()
    
    # Step 1: Document Upload & Analysis
    st.subheader("Step 1️⃣: Analyze Your Current Knowledge")
    st.markdown("Upload a sample of your work or notes to help us understand your current level")
    
    col1, col2 = st.columns(2)
    
    with col1:
        uploaded_file = st.file_uploader(
            "📄 Upload sample work (TXT, PDF, DOCX):",
            type=["txt", "pdf", "docx"],
            key="onboard_file"
        )
        
        if uploaded_file is not None:
            filename = uploaded_file.name
            if uploaded_file.type == "text/plain":
                content = uploaded_file.read().decode("utf-8")
            else:
                st.info("📝 For this sample, please upload TXT files. You can upload PDF/DOCX later in the dashboard.")
                content = None
                
            if content and len(content.split()) >= 50:
                # Analyze with LLM
                with st.spinner("🔍 Analyzing your work..."):
                    # Get evaluation
                    eval_result = evaluator.evaluate_document(content, "General", "Initial Assessment")
                    
                    # Use LLM to infer education level
                    inference_prompt = f"""
                    Based on this student's written work, what is their likely education level?
                    
                    Analysis metrics:
                    - Overall quality: {eval_result.get('overall_score', 0)}/10
                    - Content depth: {eval_result.get('content_score', 0)}/10
                    - Structure quality: {eval_result.get('structure_score', 0)}/10
                    
                    Student work excerpt:
                    {content[:500]}...
                    
                    Determine if they are:
                    1. 🏫 School Level (High School/Grades 9-12) - Basic understanding, starting learner
                    2. 🎓 PUC Level (Pre-University) - Intermediate knowledge, preparing for advanced
                    3. 🏢 Degree Level (University/College) - Advanced knowledge, specialized study
                    
                    Respond with ONLY one of: "School", "PUC", or "Degree"
                    """
                    
                    # Get level inference (simulate if in demo mode)
                    score = eval_result.get('overall_score', 5)
                    if score < 4:
                        inferred_level = "School"
                    elif score < 7:
                        inferred_level = "PUC"
                    else:
                        inferred_level = "Degree"
                    
                    st.session_state.inferred_level = inferred_level
                    st.session_state.document_score = score
                    st.session_state.analysis_done = True
                    
                    # Show analysis results
                    st.success("✅ Analysis Complete!")
                    
                    col_a, col_b, col_c = st.columns(3)
                    with col_a:
                        st.metric("📊 Quality Score", f"{score:.1f}/10")
                    with col_b:
                        st.metric("📈 Depth", f"{eval_result.get('content_score', 0):.1f}/10")
                    with col_c:
                        st.metric("🏗️ Structure", f"{eval_result.get('structure_score', 0):.1f}/10")
                    
                    st.info(f"📌 **Inferred Level: {inferred_level} Student**")
                    st.markdown(f"_Based on your work analysis, we recommend starting at {inferred_level} level._")
    
    with col2:
        st.markdown("**Or Start Without Analysis:**")
        if st.button("Skip Analysis ⏭️", use_container_width=True):
            st.session_state.analysis_done = True
            st.session_state.inferred_level = None
            st.session_state.document_score = None
            st.rerun()
    
    st.divider()
    
    # Step 2: Select Education Level
    if st.session_state.get("analysis_done", False):
        st.subheader("Step 2️⃣: Select Your Education Level")
        
        # Get education levels
        levels = db.get_education_levels()
        
        # Create level options
        level_options = {level['level_name']: level['level_id'] for level in levels}
        
        # Recommend based on analysis
        inferred = st.session_state.get("inferred_level")
        
        if inferred:
            # Find matching level
            selected_level_name = None
            for level_name in level_options.keys():
                if inferred in level_name:
                    selected_level_name = level_name
                    break
            
            st.info(f"💡 **Recommended:** {selected_level_name}")
            
            chosen_level = st.radio(
                "Select your education level:",
                options=list(level_options.keys()),
                index=list(level_options.keys()).index(selected_level_name) if selected_level_name else 0,
                key="education_level"
            )
        else:
            chosen_level = st.radio(
                "Select your education level:",
                options=list(level_options.keys()),
                key="education_level"
            )
        
        chosen_level_id = level_options[chosen_level]
        st.session_state.chosen_level_id = chosen_level_id
        st.session_state.chosen_level_name = chosen_level
        
        st.divider()
        
        # Step 3: Select Courses
        st.subheader("Step 3️⃣: Select Your Courses")
        st.markdown(f"Choose courses for **{chosen_level}** level")
        
        # Get courses for selected level
        courses = db.get_courses_for_level(chosen_level_id)
        
        if courses:
            selected_courses = []
            
            # Group courses for better display
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("**Available Courses:**")
            
            with col2:
                st.markdown("**Duration:** 8-12 weeks each")
            
            st.divider()
            
            # Create checkboxes for each course
            columns = st.columns(2)
            
            for idx, course in enumerate(courses):
                col = columns[idx % 2]
                
                with col:
                    # Display course as a nice card
                    st.markdown(f"""
                    <div style='background-color: #1e1e1e; padding: 12px; border-radius: 8px; margin-bottom: 10px;'>
                        <strong>{course['course_name']}</strong><br>
                        <small>{course['course_code']}</small><br>
                        <tiny>{course['description']}</tiny><br>
                        ⏱️ {course['duration_weeks']} weeks
                    </div>
                    """, unsafe_allow_html=True)
                    
                    if st.checkbox(f"Enroll in {course['course_name']}", key=f"course_{course['course_id']}"):
                        selected_courses.append(course['course_id'])
            
            st.session_state.selected_course_ids = selected_courses
            
            if selected_courses:
                st.success(f"✅ {len(selected_courses)} course(s) selected")
                
                # Show selected courses summary
                selected_course_names = [c['course_name'] for c in courses if c['course_id'] in selected_courses]
                for name in selected_course_names:
                    st.write(f"✓ {name}")
            else:
                st.warning("Please select at least one course to continue")
            
            st.divider()
            
            # Step 4: Complete Registration
            st.subheader("Step 4️⃣: Complete Your Registration")
            
            if st.button("🎯 Finalize Registration", use_container_width=True, type="primary"):
                if selected_courses:
                    # This will be called by the dashboard after user emails/password
                    st.session_state.ready_for_registration = True
                    st.success("✅ Ready to create your account! Click 'Proceed' below.")
                    st.rerun()
                else:
                    st.error("❌ Please select at least one course")
        else:
            st.error("No courses available for this level")
    
    # Navigation
    col1, col2 = st.columns([1, 1])
    with col1:
        if st.button("← Back to Login", use_container_width=True):
            st.session_state.show_onboarding = False
            st.session_state.analysis_done = False
            st.session_state.inferred_level = None
            st.session_state.document_score = None
            st.session_state.chosen_level_id = None
            st.session_state.chosen_level_name = None
            st.session_state.selected_course_ids = []
            st.session_state.ready_for_registration = False
            st.rerun()
    
    with col2:
        if st.session_state.get("ready_for_registration", False):
            if st.button("Proceed to Account Creation →", use_container_width=True, type="primary"):
                st.session_state.current_page = "register_complete"
                st.rerun()


def complete_registration_with_onboarding(user_id: str, username: str, email: str, password: str):
    """Complete registration with onboarding data"""
    
    db = Database()
    
    # Register user
    success = db.register_user(username, email, password)
    
    if success:
        # Get the user_id from database
        user_data = db.verify_user(username, password)
        
        if user_data:
            # Create education profile
            level_id = st.session_state.get("chosen_level_id")
            inferred_level = st.session_state.get("inferred_level")
            doc_score = st.session_state.get("document_score")
            
            db.create_education_profile(
                user_data,
                level_id=level_id,
                inferred_level=inferred_level,
                document_score=doc_score
            )
            
            # Enroll in courses
            course_ids = st.session_state.get("selected_course_ids", [])
            if course_ids:
                db.enroll_student_in_courses(user_data, course_ids)
            
            return True, user_data
    
    return False, None


def onboarding_for_existing_user_page(user_id: int):
    """Onboarding page for already logged-in users"""
    
    db = Database()
    evaluator = DocumentEvaluator()
    llm = LLMEvaluator(demo_mode=True)
    
    st.title("🎓 Complete Your Learning Profile")
    st.markdown("Let's set up your personalized learning experience")
    
    st.divider()
    
    # Step 1: Document Upload & Analysis
    st.subheader("Step 1️⃣: Analyze Your Current Knowledge")
    st.markdown("Upload a sample of your work or notes to help us understand your current level")
    
    col1, col2 = st.columns(2)
    
    with col1:
        uploaded_file = st.file_uploader(
            "📄 Upload sample work (TXT, PDF, DOCX):",
            type=["txt", "pdf", "docx"],
            key="onboard_file_existing"
        )
        
        if uploaded_file is not None:
            filename = uploaded_file.name
            if uploaded_file.type == "text/plain":
                content = uploaded_file.read().decode("utf-8")
            else:
                st.info("📝 For this sample, please upload TXT files.")
                content = None
                
            if content and len(content.split()) >= 50:
                with st.spinner("🔍 Analyzing your work..."):
                    eval_result = evaluator.evaluate_document(content, "General", "Initial Assessment")
                    
                    score = eval_result.get('overall_score', 5)
                    if score < 4:
                        inferred_level = "School"
                    elif score < 7:
                        inferred_level = "PUC"
                    else:
                        inferred_level = "Degree"
                    
                    st.session_state.inferred_level = inferred_level
                    st.session_state.document_score = score
                    st.session_state.analysis_done = True
                    
                    st.success("✅ Analysis Complete!")
                    
                    col_a, col_b, col_c = st.columns(3)
                    with col_a:
                        st.metric("📊 Quality Score", f"{score:.1f}/10")
                    with col_b:
                        st.metric("📈 Depth", f"{eval_result.get('content_score', 0):.1f}/10")
                    with col_c:
                        st.metric("🏗️ Structure", f"{eval_result.get('structure_score', 0):.1f}/10")
                    
                    st.info(f"📌 **Inferred Level: {inferred_level} Student**")
    
    with col2:
        st.markdown("**Or Start Without Analysis:**")
        if st.button("Skip Analysis ⏭️", use_container_width=True, key="skip_analysis_existing"):
            st.session_state.analysis_done = True
            st.session_state.inferred_level = None
            st.session_state.document_score = None
            st.rerun()
    
    st.divider()
    
    # Step 2: Select Education Level
    if st.session_state.get("analysis_done", False):
        st.subheader("Step 2️⃣: Select Your Education Level")
        
        levels = db.get_education_levels()
        level_options = {level['level_name']: level['level_id'] for level in levels}
        
        inferred = st.session_state.get("inferred_level")
        
        if inferred:
            selected_level_name = None
            for level_name in level_options.keys():
                if inferred in level_name:
                    selected_level_name = level_name
                    break
            
            st.info(f"💡 **Recommended:** {selected_level_name}")
            
            chosen_level = st.radio(
                "Select your education level:",
                options=list(level_options.keys()),
                index=list(level_options.keys()).index(selected_level_name) if selected_level_name else 0,
                key="education_level_existing"
            )
        else:
            chosen_level = st.radio(
                "Select your education level:",
                options=list(level_options.keys()),
                key="education_level_existing"
            )
        
        chosen_level_id = level_options[chosen_level]
        st.session_state.chosen_level_id = chosen_level_id
        st.session_state.chosen_level_name = chosen_level
        
        st.divider()
        
        # Step 3: Select Courses
        st.subheader("Step 3️⃣: Select Your Courses")
        st.markdown(f"Choose courses for **{chosen_level}** level")
        
        courses = db.get_courses_for_level(chosen_level_id)
        
        if courses:
            selected_courses = []
            
            st.markdown("**Available Courses:**")
            st.divider()
            
            columns = st.columns(2)
            
            for idx, course in enumerate(courses):
                col = columns[idx % 2]
                
                with col:
                    st.markdown(f"""
                    <div style='background-color: #1e1e1e; padding: 12px; border-radius: 8px; margin-bottom: 10px;'>
                        <strong>{course['course_name']}</strong><br>
                        <small>{course['course_code']}</small><br>
                        <tiny>{course['description']}</tiny><br>
                        ⏱️ {course['duration_weeks']} weeks
                    </div>
                    """, unsafe_allow_html=True)
                    
                    if st.checkbox(f"Enroll in {course['course_name']}", key=f"course_existing_{course['course_id']}"):
                        selected_courses.append(course['course_id'])
            
            st.session_state.selected_course_ids = selected_courses
            
            if selected_courses:
                st.success(f"✅ {len(selected_courses)} course(s) selected")
                selected_course_names = [c['course_name'] for c in courses if c['course_id'] in selected_courses]
                for name in selected_course_names:
                    st.write(f"✓ {name}")
            else:
                st.warning("Please select at least one course to continue")
            
            st.divider()
            
            # Step 4: Complete Onboarding
            st.subheader("Step 4️⃣: Complete Your Setup")
            
            if st.button("✅ Complete Onboarding", use_container_width=True, type="primary"):
                if selected_courses:
                    # Create education profile for logged-in user
                    level_id = st.session_state.get("chosen_level_id")
                    inferred_level = st.session_state.get("inferred_level")
                    doc_score = st.session_state.get("document_score")
                    
                    db.create_education_profile(
                        user_id,
                        level_id=level_id,
                        inferred_level=inferred_level,
                        document_score=doc_score
                    )
                    
                    # Enroll in courses
                    course_ids = st.session_state.get("selected_course_ids", [])
                    if course_ids:
                        db.enroll_student_in_courses(user_id, course_ids)
                    
                    # Reset session state
                    st.session_state.analysis_done = False
                    st.session_state.inferred_level = None
                    st.session_state.document_score = None
                    st.session_state.chosen_level_id = None
                    st.session_state.chosen_level_name = None
                    st.session_state.selected_course_ids = []
                    
                    st.success("✅ Onboarding Complete! Your profile is ready.")
                    st.info("Redirecting to your profile...")
                    st.session_state.current_page = "profile"
                    st.rerun()
                else:
                    st.error("❌ Please select at least one course")
        else:
            st.error("No courses available for this level")
    
    st.divider()
    
    if st.button("← Back to Profile", use_container_width=True):
        st.session_state.current_page = "profile"
        st.session_state.analysis_done = False
        st.session_state.inferred_level = None
        st.session_state.document_score = None
        st.rerun()
