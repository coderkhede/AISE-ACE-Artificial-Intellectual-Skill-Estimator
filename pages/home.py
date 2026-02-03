import streamlit as st
from PIL import Image

# --- PAGE CONFIG ---
st.set_page_config(page_title="Home - AISE", layout="wide")

# --- CUSTOM CSS FOR NAVBAR ---
st.markdown("""
    <style>
    .nav-container {
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding: 10px 0px;
        border-bottom: 2px solid #f0f2f6;
        margin-bottom: 30px;
    }
    .user-info {
        font-weight: bold;
        color: #4CAF50;
    }
    </style>
    """, unsafe_allow_html=True)

# --- NAVBAR IMPLEMENTATION ---
# We use 3 columns: [Left: Logo] [Middle: Links] [Right: User Info]
navbar_cols = st.columns([1, 3, 1])

with navbar_cols[0]:
    # Replace 'assets/aise_logo.png' with your actual path
    try:
        logo = Image.open("assets/aise_logo.png")
        st.image(logo, width=80)
    except:
        st.subheader("AISE") # Fallback if image isn't found

with navbar_cols[1]:
    # Middle: Placeholder for future pages
    st.markdown("<div style='text-align: center; padding-top: 15px;'>"
                "<b>Assessment</b> &nbsp;&nbsp; | &nbsp;&nbsp; "
                "<b>Roadmap</b> &nbsp;&nbsp; | &nbsp;&nbsp; "
                "<b>Interview Prep</b>"
                "</div>", unsafe_allow_html=True)

with navbar_cols[2]:
    # Right: User Information
    username = st.session_state.get("username", "Guest")
    st.markdown(f"<div style='text-align: right; padding-top: 15px;'>"
                f"👤 <span class='user-info'>{username}</span>"
                "</div>", unsafe_allow_html=True)

st.divider()

# --- REST OF YOUR HOME PAGE CONTENT ---
st.title("Welcome to AISE Dashboard")
st.write("Your personalized AI skill estimation starts here.")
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