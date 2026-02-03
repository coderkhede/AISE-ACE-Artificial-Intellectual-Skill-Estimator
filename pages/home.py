import streamlit as st
from PIL import Image

# 1. SECURITY GUARD (Must be at the top)
if not st.session_state.get("logged_in", False):
    st.switch_page("login.py")

# 2. PAGE CONFIG
st.set_page_config(page_title="Home - AISE", layout="wide")

# 3. CUSTOM CSS FOR NAVBAR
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
    /* Simple styling to make checkboxes look cleaner in a grid */
    .stCheckbox {
        padding: 5px;
    }
    </style>
    """, unsafe_allow_html=True)

# 4. NAVBAR IMPLEMENTATION
navbar_cols = st.columns([1, 3, 1])

with navbar_cols[0]:
    try:
        # Ensure your logo is saved as 'aise_logo.png' in the 'assets' folder
        logo = Image.open("assets/aise_logo.png")
        st.image(logo, width=100)
    except:
        st.subheader("🚀 AISE")

with navbar_cols[1]:
    st.markdown("<div style='text-align: center; padding-top: 25px;'>"
                "<b>Assessment</b> &nbsp;&nbsp; | &nbsp;&nbsp; "
                "<b>Roadmap</b> &nbsp;&nbsp; | &nbsp;&nbsp; "
                "<b>Interview Prep</b>"
                "</div>", unsafe_allow_html=True)

with navbar_cols[2]:
    username = st.session_state.get("username", "User")
    st.markdown(f"<div style='text-align: right; padding-top: 25px;'>"
                f"👤 <span class='user-info'>{username}</span>"
                "</div>", unsafe_allow_html=True)

st.divider()

# 5. DASHBOARD CONTENT
st.title("🏠 Dashboard")
st.write(f"Welcome back, **{username}**! Your AI-conceived roadmap is ready.")

# Metrics Section
m_col1, m_col2 = st.columns(2)
with m_col1:
    st.metric(label="Readiness Score", value="72%", delta="12%")
with m_col2:
    st.metric(label="Tests Attempted", value="4", delta="1")

st.divider()

# 6. SUBJECT SELECTION SECTION
st.header("📊 Skill Estimator: Subject Selection")
st.write("Choose the areas you want the AI to assess right now:")

subjects = [
    "Python", "Data Science", "Machine Learning", "Deep Learning", 
    "NLP", "Computer Vision", "Quantitative Aptitude", "Logical Reasoning", 
    "Verbal Ability", "Object-Oriented Programming", "Systems Design", 
    "Database Management Systems"
]

# Displaying checkboxes in a 3-column grid for better UI
cols = st.columns(3)
selected_subjects = []

for i, subject in enumerate(subjects):
    if cols[i % 3].checkbox(subject, key=subject):
        selected_subjects.append(subject)

st.write("") # Spacer
if st.button("Start AI Assessment", type="primary"):
    if not selected_subjects:
        st.warning("Please select at least one subject to begin.")
    else:
        st.session_state.selected_subjects = selected_subjects
        st.success(f"Preparing assessment for: {', '.join(selected_subjects)}")
        st.switch_page("pages/assessment.py")

# 7. LOGOUT (Sidebar)
if st.sidebar.button("Logout"):
    st.session_state.logged_in = False
    st.switch_page("login.py")