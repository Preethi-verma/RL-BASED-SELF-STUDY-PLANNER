import streamlit as st
import pandas as pd
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database import Database

def student_profile_page(user_id):
    """Display student profile with education level and enrolled courses"""
    
    db = Database()
    
    st.title("👤 Your Learning Profile")
    
    # Get education profile
    profile = db.get_education_profile(user_id)
    
    if profile:
        # Display education profile
        st.subheader("🎓 Education Profile")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            level_id = profile.get('level_id')
            if level_id:
                levels = db.get_education_levels()
                for level in levels:
                    if level['level_id'] == level_id:
                        st.metric("📚 Current Level", level['level_name'].split()[-1])
                        st.caption(level['description'])
                        break
            else:
                st.metric("📚 Current Level", "Not Set")
        
        with col2:
            inferred = profile.get('inferred_level', 'Not determined')
            st.metric("🤖 Inferred Level", inferred if inferred else "N/A")
        
        with col3:
            score = profile.get('document_analysis_score', 0)
            if score:
                st.metric("📊 Analysis Score", f"{score:.1f}/10")
            else:
                st.metric("📊 Analysis Score", "Not assessed")
        
        st.divider()
        
        # Display enrolled courses
        st.subheader("📖 Your Courses")
        
        courses = db.get_user_courses(user_id)
        
        if courses:
            # Create course cards
            for idx, course in enumerate(courses):
                with st.container(border=True):
                    col1, col2, col3 = st.columns([2, 1, 1])
                    
                    with col1:
                        st.markdown(f"**{course['course_name']}**")
                        st.caption(f"📌 {course['course_code']}")
                        st.markdown(f"_{course['description']}_")
                    
                    with col2:
                        st.metric("Progress", f"{course['completion_percentage']:.0f}%")
                    
                    with col3:
                        status_color = "🟢" if course['status'] == 'active' else "🔘"
                        st.metric("Status", status_color)
                    
                    # Progress bar
                    progress = int(course['completion_percentage'])
                    st.progress(progress / 100 if progress > 0 else 0.05)
                    
                    # Tools
                    col_view, col_study = st.columns(2)
                    with col_view:
                        st.button(f"📖 View Course", use_container_width=True, key=f"view_course_{idx}")
                    with col_study:
                        st.button(f"📝 Study Materials", use_container_width=True, key=f"study_course_{idx}")
                
                st.write("")  # Spacing
                
            # Show courses summary
            st.divider()
            
            df_courses = pd.DataFrame([{
                '📚 Course': c['course_name'],
                '📌 Code': c['course_code'],
                '⏱️ Duration': '8-12 weeks',
                '📊 Progress': f"{c['completion_percentage']:.0f}%",
                '🔄 Status': c['status']
            } for c in courses])
            
            st.dataframe(df_courses, use_container_width=True, hide_index=True)
            
        else:
            st.info("📭 You haven't enrolled in any courses yet. Start exploring courses in the Study Plans section!")
        
        st.divider()
        
        # Additional options
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("🔄 Update Profile", use_container_width=True):
                st.session_state.show_profile_update = True
                st.rerun()
        
        with col2:
            if st.button("➕ Enroll in More Courses", use_container_width=True):
                st.session_state.show_course_enrollment = True
                st.rerun()
        
        with col3:
            if st.button("📊 View Analytics", use_container_width=True):
                st.session_state.current_page = "progress"
                st.rerun()
    
    else:
        st.warning("📋 No education profile found. Please complete onboarding.")
        
        if st.button("🎯 Complete Onboarding", use_container_width=True, type="primary"):
            st.session_state.current_page = "onboarding"
            st.rerun()
