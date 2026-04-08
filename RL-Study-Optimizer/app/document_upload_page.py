import streamlit as st
import os
import tempfile
import pandas as pd
import sys
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def document_upload_page(user_id):
    """Document upload and evaluation page"""
    from database import Database
    from document_evaluator import DocumentEvaluator
    from study_plan_generator import StudyPlanGenerator
    
    db = Database()
    evaluator = DocumentEvaluator()
    planner = StudyPlanGenerator()
    
    st.title("📤 Upload Study Materials")
    st.markdown("Upload your notes, chapters, or topics to get personalized study plans and evaluations")
    
    st.divider()
    
    # File upload section
    col1, col2 = st.columns(2)
    
    with col1:
        uploaded_file = st.file_uploader(
            "📄 Upload your notes (TXT, PDF, DOCX):",
            type=["txt", "pdf", "docx"],
            help="Upload any document containing your study notes"
        )
    
    with col2:
        subject = st.selectbox(
            "📚 Subject Area:",
            ["Math", "Physics", "Chemistry", "Biology", "Programming"],
            key="doc_subject"
        )
    
    col1, col2 = st.columns(2)
    
    with col1:
        chapter = st.text_input("📖 Chapter/Topic Name:", placeholder="e.g., Chapter 5 - Calculus")
    
    with col2:
        difficulty = st.radio("⭐ Estimated Level:", ["Level 1", "Level 2"], horizontal=True, label_visibility="collapsed")
    
    st.divider()
    
    # Or paste content directly
    st.subheader("Or Paste Your Notes Directly:")
    pasted_content = st.text_area(
        "📝 Paste your study notes here:",
        height=200,
        placeholder="Paste your study material here... (minimum 100 words)",
        key="pasted_notes"
    )
    
    st.divider()
    
    # Process upload or pasted content
    col1, col2 = st.columns(2)
    
    process_file = False
    content_to_evaluate = None
    filename = None
    
    with col1:
        if uploaded_file is not None:
            if st.button("📤 Analyze Uploaded Document", type="primary", use_container_width=True):
                process_file = True
                filename = uploaded_file.name
                
                # Read file content
                if uploaded_file.type == "text/plain":
                    content_to_evaluate = uploaded_file.read().decode("utf-8")
                elif uploaded_file.type == "application/pdf":
                    try:
                        import PyPDF2
                        pdf_reader = PyPDF2.PdfReader(uploaded_file)
                        content_to_evaluate = "\n".join([page.extract_text() for page in pdf_reader.pages])
                    except:
                        st.error("❌ PDF processing not available. Please paste content or use TXT format.")
                        process_file = False
                elif uploaded_file.type == "application/vnd.openxmlformats-officedocument.wordprocessingml.document":
                    try:
                        from docx import Document
                        doc = Document(uploaded_file)
                        content_to_evaluate = "\n".join([para.text for para in doc.paragraphs])
                    except:
                        st.error("❌ DOCX processing not available. Please paste content or use TXT format.")
                        process_file = False
    
    with col2:
        if pasted_content.strip():
            if st.button("📝 Analyze Pasted Notes", type="primary", use_container_width=True):
                process_file = True
                filename = f"pasted_notes_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
                content_to_evaluate = pasted_content
    
    # Evaluate document
    if process_file and content_to_evaluate:
        # Check minimum length
        word_count = len(content_to_evaluate.split())
        
        if word_count < 50:
            st.error("❌ Document is too short. Please provide at least 50 words of content.")
        else:
            with st.spinner("🔍 Analyzing your document..."):
                # Evaluate
                evaluation = evaluator.evaluate_document(content_to_evaluate, subject, chapter)
                
                # Save to database
                diff_level = 1 if "Level 1" in difficulty else 2
                file_size = len(content_to_evaluate.encode('utf-8'))
                
                doc_id = db.save_document(
                    user_id,
                    filename or "uploaded_document.txt",
                    subject,
                    chapter,
                    file_path="",
                    file_size=file_size,
                    word_count=word_count,
                    content_preview=content_to_evaluate[:500]
                )
                
                # Extract metrics
                metrics = evaluation.get('metrics', {})
                
                # Save evaluation with proper parameters
                db.save_document_evaluation(
                    doc_id,
                    user_id,
                    evaluation.get('overall_score', 0),
                    evaluation.get('content_score', 0),
                    evaluation.get('structure_score', 0),
                    evaluation.get('llm_score', 0),
                    metrics.get('completeness', 0),
                    metrics.get('clarity', 0),
                    metrics.get('organization', 0),
                    metrics.get('depth', 0),
                    evaluation.get('feedback', ''),
                    evaluation.get('recommendations', '')
                )
                
                st.session_state.latest_evaluation = evaluation
                st.session_state.latest_doc_id = doc_id
                st.session_state.latest_subject = subject
                st.session_state.latest_difficulty = diff_level
    
    # Display evaluation results
    if "latest_evaluation" in st.session_state:
        eval_result = st.session_state.latest_evaluation
        stats = eval_result.get('statistics', {})
        metrics = eval_result.get('metrics', {})
        
        st.divider()
        st.subheader("📊 Document Analysis Results")
        
        # Overall score
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            score = eval_result.get('overall_score', 0)
            st.metric("📈 Overall Score", f"{score:.1f}/10")
        
        with col2:
            st.metric("📝 Word Count", stats.get('word_count', 0))
        
        with col3:
            st.metric("📎 Paragraphs", stats.get('paragraphs', 0))
        
        with col4:
            difficulty_level = 2 if score >= 6 else 1
            st.metric("⭐ Difficulty", f"Level {difficulty_level}")
        
        st.divider()
        
        # Detailed scores
        st.subheader("🎯 Detailed Analysis")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("📐 Content Score", f"{eval_result.get('content_score', 0):.1f}/10")
        with col2:
            st.metric("🏗️ Structure Score", f"{eval_result.get('structure_score', 0):.1f}/10")
        with col3:
            st.metric("🤖 LLM Score", f"{eval_result.get('llm_score', 0):.1f}/10")
        with col4:
            st.metric("🧠 Depth", f"{metrics.get('depth', 0):.1f}/10")
        
        st.divider()
        
        # Key elements found
        st.subheader("✅ Content Elements Found")
        
        elements_found = []
        if stats.get('has_headings'):
            elements_found.append("📖 Headings/Sections")
        if stats.get('has_examples'):
            elements_found.append("💡 Examples")
        if stats.get('has_formulas'):
            elements_found.append("📐 Formulas/Equations")
        if stats.get('has_definitions'):
            elements_found.append("📚 Definitions")
        
        if elements_found:
            for elem in elements_found:
                st.write(f"✓ {elem}")
        else:
            st.write("⚠️ Limited content structure detected")
        
        st.divider()
        
        # Quality metrics
        st.subheader("📊 Quality Metrics")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.metric("📋 Completeness", f"{metrics.get('completeness', 0):.1f}/10")
            st.metric("💬 Clarity", f"{metrics.get('clarity', 0):.1f}/10")
        
        with col2:
            st.metric("🏗️ Organization", f"{metrics.get('organization', 0):.1f}/10")
            st.metric("📈 Depth", f"{metrics.get('depth', 0):.1f}/10")
        
        st.divider()
        
        # Feedback
        st.subheader("💡 Feedback")
        feedback_text = eval_result.get('feedback', 'Study material evaluated.')
        st.info(feedback_text)
        
        st.divider()
        
        # Recommendations
        st.subheader("📋 Recommendations")
        recommendations = eval_result.get('recommendations', '')
        if recommendations:
            st.write(recommendations)
        else:
            st.write("✓ Your study material is well-structured. Continue with regular reviews!")
        
        # Generate study plan from document
        st.subheader("📚 Generate Study Plan")
        
        if st.button("🎯 Create Personalized Study Plan from This Document", type="primary", use_container_width=True):
            # Generate plan based on evaluation
            score = eval_result.get('readiness_score', eval_result.get('overall_score', 5))
            diff = st.session_state.latest_difficulty
            subj = st.session_state.latest_subject
            
            plan = planner.generate_plan(subj, diff, score * 10)  # Convert to percentage
            
            # Save plan
            plan_id = db.create_study_plan(
                user_id,
                subj,
                diff,
                int(plan['estimated_duration_weeks'] * 7)
            )
            
            st.success(f"✅ Study plan created! Duration: {plan['estimated_duration_weeks']:.1f} weeks")
            
            # Show plan summary
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("💪 Intensity", plan['study_intensity'])
            with col2:
                st.metric("⏲️ Daily Hours", plan['daily_study_hours'])
            with col3:
                st.metric("📅 Study Days/Week", plan['study_frequency'])
            with col4:
                st.metric("📖 Topics", len(plan['topics']))
            
            st.info(f"**Plan Overview:** {plan.get('recommendation', 'Your personalized study plan is ready!')}")
    
    st.divider()
    
    # Recent uploads
    st.subheader("📜 Your Recent Uploads")
    
    recent_docs = db.get_user_documents(user_id, limit=5) if hasattr(db.get_user_documents, '__call__') else []
    
    if recent_docs:
        df_docs = []
        for doc in recent_docs:
            # Get evaluation for this document
            eval_data = db.get_document_evaluation(doc['document_id'])
            score = eval_data['overall_score'] if eval_data else 0
            
            df_docs.append({
                '📁 File': doc['filename'][:30],
                '📚 Subject': doc['subject'],
                '📊 Score': f"{score:.1f}/10" if score > 0 else "N/A",
                '📝 Words': doc.get('word_count', 0),
                '📅 Date': doc['created_at'][:10] if doc.get('created_at') else 'N/A'
            })
        
        if df_docs:
            st.dataframe(pd.DataFrame(df_docs), use_container_width=True, hide_index=True)
    else:
        st.info("📭 No documents uploaded yet. Start by uploading your first study material!")
