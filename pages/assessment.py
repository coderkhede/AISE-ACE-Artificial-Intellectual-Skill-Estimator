import streamlit as st
import time
from ai_handler import generate_questions

st.set_page_config(page_title="AI Assessment", layout="centered")

# --- INITIALIZE STATE ---
if "user_answers" not in st.session_state:
    st.session_state.user_answers = {}

if "questions" not in st.session_state:
    if "selected_subjects" not in st.session_state or not st.session_state.selected_subjects:
        st.error("No subjects selected! Redirecting to Home...")
        time.sleep(2)
        st.switch_page("home.py") # Adjust name to match your file

    with st.spinner("AI is generating your custom test..."):
        st.session_state.questions = generate_questions(st.session_state.selected_subjects)
        st.session_state.current_idx = 0
        st.session_state.start_time = time.time()

# Ensure we have questions before proceeding
if not st.session_state.questions:
    st.error("Could not load questions. Please go back and try again.")
    st.stop()

# --- TIMER LOGIC ---
elapsed_time = time.time() - st.session_state.start_time
remaining_time = max(0, 30 - int(elapsed_time))

# --- UI DISPLAY ---
st.title("⏱️ AISE Assessment")

# Progress
total_q = len(st.session_state.questions)
curr_idx = st.session_state.current_idx
progress = (curr_idx + 1) / total_q
st.progress(progress)
st.write(f"Question {curr_idx + 1} of {total_q}")

# Timer Warning
if remaining_time <= 5:
    st.error(f"Time Remaining: {remaining_time}s")
else:
    st.subheader(f"Time Remaining: {remaining_time}s")

# Display Question Data
q_data = st.session_state.questions[curr_idx]

st.write(f"### {q_data['question']}")

# Display Options (ONE radio button is enough)
user_choice = st.radio(
    "Select the correct answer:", 
    q_data['options'], 
    index=None, 
    key=f"q_{curr_idx}"
)

# --- NAVIGATION & SAVING ---
col1, col2 = st.columns(2)

def move_to_next():
    # Save current answer to session state
    st.session_state.user_answers[curr_idx] = user_choice
    
    if st.session_state.current_idx < total_q - 1:
        st.session_state.current_idx += 1
        st.session_state.start_time = time.time()
        st.rerun()
    else:
        # If it's the last question, go to dashboard
        st.switch_page("pages/dashboard.py")

# Auto-move if time hits 0
if remaining_time == 0:
    st.warning("Time's up! Moving to next...")
    time.sleep(1)
    move_to_next()

with col1:
    if st.button("Next Question ➡️"):
        if user_choice is None:
            st.warning("Please select an answer first!")
        else:
            
            move_to_next()

with col2:
    if st.button("Finish & Exit"):
        st.session_state.user_answers[curr_idx] = user_choice
        st.switch_page("pages/dashboard.py")

# --- AUTO-REFRESH TIMER ---
if remaining_time > 0:
    time.sleep(1)
    st.rerun()