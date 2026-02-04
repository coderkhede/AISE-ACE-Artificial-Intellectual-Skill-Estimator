import streamlit as st

st.title("📊 Your Assessment Dashboard")

if "questions" not in st.session_state or not st.session_state.user_answers:
    st.warning("No assessment data found. Please complete the test first.")
else:
    correct_count = 0
    total_questions = len(st.session_state.questions)
    
    # Calculate Results
    results = []
    for q in st.session_state.questions:
        user_ans = st.session_state.user_answers.get(q['id'] -1, "Not Answered")
        is_correct = (user_ans == q['answer'])
        if is_correct:
            correct_count += 1
        
        results.append({
            "ID": q['id'],
            "Question": q['question'],
            "Your Answer": user_ans,
            "Correct Answer": q['answer'],
            "Status": "✅ Correct" if is_correct else "❌ Wrong"
        })

    # Display Metrics
    col1, col2 = st.columns(2)
    col1.metric("Total Score", f"{correct_count}/{total_questions}")
    col2.metric("Percentage", f"{(correct_count/total_questions)*100:.1f}%")

    # Display Detail Table
    st.table(results)