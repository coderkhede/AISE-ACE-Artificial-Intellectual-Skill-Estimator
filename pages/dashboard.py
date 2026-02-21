import streamlit as st
import json
from ai_handler import analyze_performance

st.title("📊 Your AI Growth Dashboard")

if "questions" not in st.session_state or "user_answers" not in st.session_state:
    st.warning("No data found!")
else:
    # --- STEP 1: GENERATE REPORT ---
    report_list = []
    correct_count = 0
    
    for i, q in enumerate(st.session_state.questions):
        user_pick = st.session_state.user_answers.get(i, "Not Answered")
        correct_text = q['options'][int(q['answer'])]
        is_correct = (user_pick == correct_text)
        if is_correct: correct_count += 1
        
        report_list.append({
            "topic": q.get('topic', 'General'),
            "status": "Correct" if is_correct else "Wrong"
        })

    # Convert report to string for AI
    report_string = json.dumps(report_list)

    # --- STEP 2: AI ANALYSIS ---
    if "analysis" not in st.session_state:
        with st.spinner("AI is analyzing your performance..."):
            raw_analysis = analyze_performance(report_string)
            if raw_analysis:
                st.session_state.analysis = json.loads(raw_analysis)

    # --- STEP 3: DISPLAY RESULTS ---
    col1, col2 = st.columns(2)
    
    with col1:
        st.success("### 💪 Strengths")
        if "analysis" in st.session_state:
            for s in st.session_state.analysis['strengths']:
                st.write(f"- {s}")
    
    with col2:
        st.error("### ⚠️ Weaknesses")
        if "analysis" in st.session_state:
            for w in st.session_state.analysis['weaknesses']:
                st.write(f"- {w}")

    if "analysis" in st.session_state:
        st.info(f"**AI Advice:** {st.session_state.analysis['advice']}")

    st.divider()
    
    # Show the table we built earlier
    st.subheader("Detailed Question Review")
    # (Insert your previous table logic here...)