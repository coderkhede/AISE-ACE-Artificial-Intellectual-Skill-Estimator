import streamlit as st

# GUARD CLAUSE: Redirect back to login if someone tries to access directly
if not st.session_state.get("logged_in", False):
    st.switch_page("login.py")

st.title("🏠 Dashboard")
st.write(f"Welcome back! Your AI-conceived roadmap is ready.")

# Sample Dashboard Metric
st.metric(label="Readiness Score", value="72%", delta="12%")

if st.sidebar.button("Logout"):
    st.session_state.logged_in = False
    st.switch_page("login.py")