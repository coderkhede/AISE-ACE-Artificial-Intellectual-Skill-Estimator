import streamlit as st
import json
from database import get_latest_analysis, get_connection

st.set_page_config(page_title="Performance Dashboard", layout="wide")

# --- 1. DATA FETCHING ---
def fetch_dashboard_data():
    user_id = st.session_state.get("user_id", 1)
    
    # Get the AI-generated Strengths/Weaknesses from the DB
    analysis = get_latest_analysis(user_id)
    
    # Get the actual question breakdown for the table
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    
    # We fetch the most recent test session for this user
    query = """
    SELECT qh.subject, qh.is_correct, qh.test_date, qh.question_text_hash
    FROM question_history qh
    WHERE qh.user_id = %s
    AND qh.test_session_id = (
        SELECT test_session_id FROM question_history 
        WHERE user_id = %s ORDER BY test_date DESC LIMIT 1
    )
    """
    cursor.execute(query, (user_id, user_id))
    breakdown = cursor.fetchall()
    conn.close()
    
    return analysis, breakdown

# --- 2. UI LAYOUT ---
st.title("📊 Your Assessment Dashboard")

analysis, breakdown = fetch_dashboard_data()

if not breakdown:
    st.warning("No test data found. Go take an assessment first!")
    st.stop()

# --- 3. TOP METRICS ---
total_q = len(breakdown)
correct_q = sum(1 for q in breakdown if q['is_correct'])
score_pct = (correct_q / total_q) * 100

col1, col2, col3 = st.columns(3)
col1.metric("Last Test Score", f"{correct_q}/{total_q}")
col2.metric("Accuracy", f"{score_percentage:.1f}%")
col3.metric("Topic", breakdown[0]['subject'])

st.divider()

# --- 4. AI INSIGHTS (From analysis_history Table) ---
if analysis:
    st.subheader("🤖 AI Performance Analysis")
    
    # Parse the JSON strings we stored in the DB
    try:
        strengths = json.loads(analysis['strengths'])
        weaknesses = json.loads(analysis['weaknesses'])
    except:
        strengths = [analysis['strengths']] # Fallback if not valid JSON
        weaknesses = [analysis['weaknesses']]

    c1, c2 = st.columns(2)
    with c1:
        with st.container(border=True):
            st.success("### 💪 Strengths")
            for s in strengths:
                st.write(f"• {s}")
                
    with c2:
        with st.container(border=True):
            st.error("### ⚠️ Weaknesses")
            for w in weaknesses:
                st.write(f"• {w}")
    
    st.info(f"💡 **AI Recommendation:** {analysis['advice']}")

# --- 5. VISUAL HISTORY ---
st.divider()
st.subheader("📝 Question History")
st.dataframe(breakdown, use_container_width=True)

# --- 6. ACTIONS ---
if st.button("Take Another Test"):
    # Clear current session data to start fresh
    if "questions" in st.session_state: del st.session_state.questions
    if "user_answers" in st.session_state: del st.session_state.user_answers
    st.switch_page("home.py")