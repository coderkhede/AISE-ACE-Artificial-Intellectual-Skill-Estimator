
import streamlit as st
import time
from ai_handler import generate_questions, analyze_performance
from database import log_test_and_prune, save_analysis_to_db
import json

st.set_page_config(page_title="AI Assessment", layout="centered")

# --- INITIALIZE STATE ---
if "user_answers" not in st.session_state:
    st.session_state.user_answers = {}

if "user_id" not in st.session_state:
    # For now, we use a default ID of 1 (Admin/Guest)
    # Once your login page is ready, this will be set there.
    st.session_state.user_id = 1
if "questions" not in st.session_state:
    if "selected_subjects" not in st.session_state or not st.session_state.selected_subjects:
        st.error("No subjects selected! Redirecting to Home...")
        time.sleep(2)
        st.switch_page("home.py") 

    with st.spinner("AI is generating your custom test..."):
        # Assuming st.session_state.user_id is set during login
        user_id = st.session_state.get("user_id", 1) 
        st.session_state.questions = generate_questions(st.session_state.selected_subjects)
        st.session_state.current_idx = 0
        st.session_state.start_time = time.time()

if not st.session_state.questions:
    st.error("Could not load questions. Please go back and try again.")
    st.stop()
def move_next():
    # Save the current answer
    st.session_state.user_answers[curr_idx] = user_choice
    
    if st.session_state.current_idx < total_q - 1:
        # Move to the next question
        st.session_state.current_idx += 1
        st.session_state.start_time = time.time()
        st.rerun()
    else:
        # AUTOMATIC REDIRECT: Final question answered, trigger submission
        handle_submission()
# --- THE SUBMISSION LOGIC ---
def handle_submission():
    user_id = st.session_state.get("user_id", 1) # Use .get() to avoid AttributeError
    user_id = st.session_state.user_id
    subject = st.session_state.selected_subjects[0]
    
    # STEP 1: Get the ID from the first DB call
    test_session_id = log_test_and_prune(user_id, subject, st.session_state.questions, st.session_state.user_answers)

    # STEP 2: Prepare the report for AI
    report_data = []
    for i, q in enumerate(st.session_state.questions):
        # KEYWORD MATCH: Ensure these keys help the AI understand the context
        report_data.append({
            "topic": q.get('topic', subject),
            "is_correct": st.session_state.user_answers.get(i) == q['options'][int(q['answer'])]
        })
    
    # STEP 3 & 4: Analyze and Save
    analysis_raw = analyze_performance(json.dumps(report_data))
    if analysis_raw:
        analysis_json = json.loads(analysis_raw)
        # KEYWORD MATCH: Passing the 'test_session_id' we got in Step 1
        save_analysis_to_db(user_id, test_session_id, analysis_json)
    st.switch_page("pages/dashboard.py")

# --- UI & NAVIGATION ---
elapsed_time = time.time() - st.session_state.start_time
remaining_time = max(0, 30 - int(elapsed_time))

st.title("⏱️ AISE Assessment")
total_q = len(st.session_state.questions)
curr_idx = st.session_state.current_idx

st.progress((curr_idx + 1) / total_q)
st.write(f"Question {curr_idx + 1} of {total_q}")

if remaining_time <= 5:
    st.error(f"Time Remaining: {remaining_time}s")
else:
    st.subheader(f"Time Remaining: {remaining_time}s")

q_data = st.session_state.questions[curr_idx]
st.write(f"### {q_data['question']}")

user_choice = st.radio(
    "Select the correct answer:", 
    q_data['options'], 
    index=None, 
    key=f"q_{curr_idx}"
)

# --- BUTTONS ---
col1, col2 = st.columns(2)

def move_next():
    st.session_state.user_answers[curr_idx] = user_choice
    if st.session_state.current_idx < total_q - 1:
        st.session_state.current_idx += 1
        st.session_state.start_time = time.time()
        st.rerun()
    else:
        handle_submission()

if remaining_time == 0:
    move_next()

with col1:
    if st.button("Next Question ➡️"):
        if user_choice is None:
            st.warning("Please select an answer first!")
        else:
            move_next()

with col2:
    if st.button("Finish & Submit"):
        st.session_state.user_answers[curr_idx] = user_choice
        handle_submission()

# --- AUTO-REFRESH ---
if remaining_time > 0:
    time.sleep(1)
    st.rerun()
if remaining_time == 0:
    st.warning("Time's up! Finalizing your results...")
    # Ensure even if they didn't pick an answer, we move forward
    if curr_idx not in st.session_state.user_answers:
        st.session_state.user_answers[curr_idx] = "None"
    
    # Wait a brief moment so they see the warning, then go to dashboard
    time.sleep(1)
    handle_submission()