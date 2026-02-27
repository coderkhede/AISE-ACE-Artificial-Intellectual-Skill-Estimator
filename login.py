import streamlit as st
from database import check_user

st.set_page_config(page_title="Login - AI Enhancer", initial_sidebar_state="collapsed")

# --- INITIALIZE LOGIN STATE ---
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "user_id" not in st.session_state:
    st.session_state.user_id = None

def login():
    st.title("🔐 AI Skill Estimator Login")
    
    # Use a container for a cleaner look
    with st.container(border=True):
        user = st.text_input("Username", placeholder="Enter your username")
        pwd = st.text_input("Password", type="password", placeholder="Enter your password")

        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("Login", use_container_width=True, type="primary"):
                # check_user should return the full database row: (id, username, password, email, ...)
                user_data = check_user(user, pwd)
                
                if user_data:
                    st.session_state.logged_in = True
                    
                    # --- THE FIX: STORE THE USER ID ---
                    # Assuming your DB row structure is: (id, username, password, ...)
                    # If user_data is a dictionary, use user_data['id']
                    # If user_data is a tuple, use user_data[0]
                    st.session_state.user_id = user_data[0] 
                    st.session_state.username = user 
                    
                    st.success("Login Successful!")
                    st.switch_page("pages/home.py")
                else:
                    st.error("Invalid Username or Password")

        with col2:
            if st.button("New User? Sign Up", use_container_width=True):
                st.switch_page("pages/signup.py")

# Run the app
if not st.session_state.logged_in:
    login()
else:
    # If already logged in, skip login and go home
    st.switch_page("pages/home.py")