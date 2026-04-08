import streamlit as st
import numpy as np
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from llm.evaluator import LLMEvaluator
from graders.composite_grader import CompositeGrader

# Page config
st.set_page_config(
    page_title="RL Study Optimizer",
    page_icon="brain",
    layout="wide"
)

# Title
st.title("Adaptive Learning Behavior Optimizer")
st.markdown("**Using Reinforcement Learning + LLM for Personalized Education**")

# Initialize session state - SIMPLIFIED
if "evaluator" not in st.session_state:
    st.session_state.evaluator = LLMEvaluator(demo_mode=True)

if "grader" not in st.session_state:
    st.session_state.grader = CompositeGrader()

if "last_action" not in st.session_state:
    st.session_state.last_action = None

evaluator = st.session_state.evaluator
grader = st.session_state.grader

# Sidebar
with st.sidebar:
    st.header("Configuration")
    student_name = st.text_input("Your Name", "Anonymous Student", key="student_name_input")
    subject = st.selectbox("Current Subject", ["Math", "Physics", "Chemistry", "History", "Biology", "Programming"], key="subject_select")
    
    st.divider()
    st.info("""
    **How to use:**
    1. Set your current study state
    2. Get RL recommendation
    3. Explain what you learned
    4. Get LLM understanding score
    5. View final composite score
    
    **Powered by RL + LLM**
    """)

st.divider()

# Main content - two columns
col1, col2 = st.columns(2)

with col1:
    st.subheader("Study State Input")
    
    focus = st.slider("Focus Level (0-1)", 0.0, 1.0, 0.6, step=0.05, key="focus_slider")
    fatigue = st.slider("Fatigue (0-1)", 0.0, 1.0, 0.4, step=0.05, key="fatigue_slider")
    retention = st.slider("Retention (0-1)", 0.0, 1.0, 0.5, step=0.05, key="retention_slider")
    study_hours = st.slider("Hours Studied Today", 0.0, 1.0, 0.3, step=0.05, key="hours_slider")
    
    state = np.array([study_hours, focus, fatigue, retention], dtype=np.float32)

with col2:
    st.subheader("RL Agent Recommendation")
    
    if st.button("Get Study Recommendation", key="rec_button", use_container_width=True):
        # Simple RL logic: recommend based on state
        if fatigue > 0.7:
            action = 1  # Break
        elif retention < 0.4:
            action = 2  # Revise
        elif focus < 0.5:
            action = 3  # Switch
        else:
            action = 0  # Study
        
        action_names = ["Study (30 min)", "Take Break (10 min)", "Revise (20 min)", "Switch Subject"]
        st.session_state.last_action = action
        
        st.success(f"**Recommended Action:** {action_names[int(action)]}")
        
        # Show reasoning
        action_reason = {
            0: "Your focus is good and fatigue is manageable. Study now to maximize learning!",
            1: "Fatigue is building up. Take a strategic break to refresh your mind.",
            2: "Now is a good time to revise and strengthen your memory.",
            3: "Switching subjects will maintain your focus and motivation."
        }
        
        st.info(f"**Why?** {action_reason.get(int(action), 'Optimize your learning.')}")

st.divider()

# Learning Evaluation Section
st.subheader("Evaluate Your Learning")
st.write("Explain what you learned in your own words:")

explanation = st.text_area(
    "What did you learn?",
    placeholder="E.g., 'Recursion is when a function calls itself. It needs a base case to stop...'",
    height=120,
    label_visibility="collapsed",
    key="explanation_area"
)

col1, col2 = st.columns(2)

with col1:
    eval_button = st.button("Evaluate Understanding", key="eval_button", use_container_width=True)

with col2:
    calc_button = st.button("Calculate Final Score", key="final_button", use_container_width=True)

if eval_button and explanation.strip():
    with st.spinner("Evaluating your understanding..."):
        llm_scores = evaluator.evaluate_understanding(explanation)
        
        # Store in session
        st.session_state.llm_scores = llm_scores
        
        # Display scores
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Clarity", f"{llm_scores['clarity']:.1f}/10")
        with col2:
            st.metric("Correctness", f"{llm_scores['correctness']:.1f}/10")
        with col3:
            st.metric("Depth", f"{llm_scores['depth']:.1f}/10")
        
        st.success(f"**Overall Score:** {llm_scores['final_score']:.1f}/10")

elif eval_button:
    st.warning("Please enter your explanation first.")

st.divider()

# Final Score
st.subheader("Final Performance Score")

if calc_button:
    if not explanation.strip():
        st.error("Please provide an explanation first.")
    else:
        with st.spinner("Calculating your score..."):
            # Get LLM scores
            if "llm_scores" not in st.session_state:
                llm_scores = evaluator.evaluate_understanding(explanation)
                st.session_state.llm_scores = llm_scores
            else:
                llm_scores = st.session_state.llm_scores
            
            # Programmatic score
            prog_score = (focus + (1.0 - fatigue) + retention) / 3.0
            
            # RL reward (based on state)
            rl_reward = (focus * 50 + (1.0 - fatigue) * 30 + retention * 20)
            
            # Composite grade
            final_result = grader.grade_final(
                rl_rewards=rl_reward,
                programmatic_score=prog_score,
                llm_score=llm_scores["final_score"]
            )
            
            st.divider()
            
            # Display components
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("RL Component", f"{final_result['rl_component']:.1f}/10", delta="Behavioral")
            with col2:
                st.metric("Behavior Score", f"{final_result['programmatic_component']:.1f}/10", delta="Consistency")
            with col3:
                st.metric("Understanding Score", f"{final_result['llm_component']:.1f}/10", delta="Clarity")
            
            st.divider()
            
            # Final score - BIG AND IMPRESSIVE
            if final_result['status'] == "PASS":
                st.success(f"""
### {final_result['grade']}

**Final Score:** {final_result['final_score']:.1f}/10 ({final_result['percentage']:.0f}%)

**Status:** {final_result['status']} - PASS

Excellent execution! Your consistent behavior and deep understanding demonstrate mastery.
                """)
            else:
                st.warning(f"""
### {final_result['grade']}

**Final Score:** {final_result['final_score']:.1f}/10 ({final_result['percentage']:.0f}%)

**Status:** {final_result['status']}

**Next Steps:**
- Deepen your understanding of key concepts
- Study more consistently (reduce fatigue)
- Use strategic breaks to optimize focus
                """)

st.divider()

# Info Section
st.info("""
### How This System Works

1. **Capture your state** - Focus, fatigue, retention levels
2. **RL suggests action** - Study, break, revise, or switch subject
3. **You explain learning** - Describe what you understood
4. **LLM evaluates quality** - Clarity, correctness, depth
5. **Get composite score** - 50% RL + 30% behavior + 20% understanding

**Grading:**
- PASS: Score >= 6.0/10
- FAIL: Score < 6.0/10
""")

st.divider()

# Footer
col1, col2, col3 = st.columns(3)
with col1:
    st.caption("Status: Demo Mode (LLM uses text analysis)")
with col2:
    st.caption("Adaptive Learning System")
with col3:
    st.caption("Hackathon 2026 | RL + LLM")
