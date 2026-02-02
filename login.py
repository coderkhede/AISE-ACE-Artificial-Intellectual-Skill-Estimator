import streamlit as st
from database import check_user

st.set_page_config(page_title="Login - AI Enhancer", initial_sidebar_state="collapsed")

# Simple logic to hide the sidebar if not logged in
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

def login():
    st.title("🔐 AI Skill Estimator Login")
    user = st.text_input("Username")
    pwd = st.text_input("Password", type="password")

    if st.button("Login"):
        # Replace with your industrial DB check later
        user_data = check_user(user, pwd)
        if user_data:
            st.session_state.logged_in = True
            st.session_state.username = user # Store for personalizing the Home page
            st.switch_page("pages/home.py")
        else:
            st.error("Invalid Username or Password")
            # PROGRAMMATIC REDIRECT
            st.switch_page("pages/home.py")

    if st.button("New User? Sign Up"):
        st.switch_page("pages/signup.py")
login()