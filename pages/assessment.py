import streamlit as st
import time
from ai_handler import generate_questions

st.set_page_config(page_title="AI Assessment", layout="centered")

# --- INITIALIZE STATE ---
if "questions" not in st.session_state:
    if "selected_subjects" not in st.session_state or not st.session_state.selected_subjects:
        st.error("No subjects selected! Redirecting to Home...")
        time.sleep(2)
        st.switch_page("pages/1_home.py")

    with st.spinner("AI is generating your custom test..."):
        st.session_state.questions = generate_questions(st.session_state.selected_subjects)
        st.session_state.current_idx = 0
        st.session_state.score = 0
        st.session_state.start_time = time.time()

# --- TIMER LOGIC ---
# Calculate remaining time
elapsed_time = time.time() - st.session_state.start_time
remaining_time = max(0, 30 - int(elapsed_time))

# Auto-submit or move next if time hits 0
if remaining_time == 0:
    st.warning("Time's up for this question!")
    # Logic to move to next question automatically could go here

# --- UI DISPLAY ---
st.title("⏱️ AISE Assessment")

# Progress bar
progress = (st.session_state.current_idx + 1) / len(st.session_state.questions)
st.progress(progress)

# Timer display
st.subheader(f"Time Remaining: {remaining_time}s")

# Display Question
q_data = st.session_state.questions[st.session_state.current_idx]
st.write(f"### Q{st.session_state.current_idx + 1}: {q_data['question']}")

# Display Options
user_choice = st.radio("Select the correct answer:", q_data['options'], index=None)

# Navigation
if st.button("Next Question"):
    if user_choice == q_data['answer']:
        st.session_state.score += 1
    
    if st.session_state.current_idx < len(st.session_state.questions) - 1:
        st.session_state.current_idx += 1
        st.session_state.start_time = time.time() # Reset timer for next Q
        st.rerun()
    else:
        st.success(f"Test Completed! Your score: {st.session_state.score}/{len(st.session_state.questions)}")
        if st.button("Go to Roadmap"):
            st.switch_page("pages/roadmap.py")

# Force refresh for timer (Streamlit trick)
if remaining_time > 0:
    time.sleep(1)
    st.rerun()