import streamlit as st
import json
from ai_handler import analyze_performance

st.set_page_config(page_title="Result Dashboard", layout="wide")

# --- INITIAL CHECKS ---
if "questions" not in st.session_state or "user_answers" not in st.session_state:
    st.warning("Please complete the assessment first!")
    st.stop()

# --- CALCULATE SCORE ---
total_q = len(st.session_state.questions)
correct_count = 0
report_list = []

for i, q in enumerate(st.session_state.questions):
    user_ans = st.session_state.user_answers.get(i)
    correct_idx = int(q['answer'])
    correct_text = q['options'][correct_idx]
    
    is_correct = (str(user_ans).strip() == str(correct_text).strip())
    if is_correct:
        correct_count += 1
    
    report_list.append({
        "topic": q.get('topic', 'General'),
        "status": "Correct" if is_correct else "Wrong"
    })

# --- TOP SCORE SECTION ---
st.title("🎯 Performance Summary")
score_percentage = (correct_count / total_q) * 100

col1, col2, col3 = st.columns(3)
col1.metric("Final Score", f"{correct_count} / {total_q}")
col2.metric("Accuracy", f"{score_percentage:.1f}%")
col3.metric("Rank", "Expert 🏆" if score_percentage >= 80 else "Learner 📚")

st.divider()

# --- AI ANALYSIS SECTION ---
if "analysis_result" not in st.session_state:
    # THE LOADING SCREEN
    with st.status("🧠 AI is analyzing your test patterns...", expanded=True) as status:
        st.write("Reviewing subject-wise performance...")
        report_json = json.dumps(report_list)
        
        analysis_data = analyze_performance(report_json)
        
        if analysis_data:
            try:
                st.session_state.analysis_result = json.loads(analysis_data)
                status.update(label="✅ Analysis Complete!", state="complete", expanded=False)
            except:
                status.update(label="❌ Formatting Error", state="error")
        else:
            status.update(label="❌ API Timeout - Please try again", state="error")

# --- DISPLAY ANALYSIS ---
if "analysis_result" in st.session_state:
    res = st.session_state.analysis_result
    
    c1, c2 = st.columns(2)
    with c1:
        st.success("### 💪 Your Strengths")
        for s in res.get('strengths', []):
            st.markdown(f"**- {s}**")
            
    with c2:
        st.error("### ⚠️ Areas for Improvement")
        for w in res.get('weaknesses', []):
            st.markdown(f"**- {w}**")
            
    st.info(f"💡 **AI Tip:** {res.get('advice', 'Keep practicing!')}")

st.divider()
# (Optional: Show Question Table below)