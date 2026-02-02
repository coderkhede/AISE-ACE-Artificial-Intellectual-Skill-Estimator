import streamlit as st
import time
from database import add_user

st.set_page_config(page_title="Sign-UP - AI Skill Enhancer")

# GUARD: Hide sidebar for registration
st.markdown("""<style>#MainMenu {visibility: hidden;} footer {visibility: hidden;} [data-testid="stSidebar"] {display: none;}</style>""", unsafe_allow_html=True)

def register_user():
    st.title("📝 Create Your Account")
    st.write("Join the AI-driven skill estimation platform.")

    with st.form("Sign-UP_form"):
        col1, col2 = st.columns(2)
        with col1:
            full_name = st.text_input("Full Name")
            email = st.text_input("Email Address")
        with col2:
            username = st.text_input("Choose Username")
            password = st.text_input("Password", type="password")
        
        submit = st.form_submit_button("Register")

        if submit:
            if add_user(full_name, email, username, password):
                 st.success("Registration Successful!")
                 time.sleep(2)
                 st.switch_page("login.py")
            else:
                st.error("Please fill in all fields.")

if st.sidebar.button("Back to Login"):
    st.switch_page("login.py")

register_user()