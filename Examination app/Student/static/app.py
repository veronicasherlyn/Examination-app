import streamlit as st
import requests

API_URL = "http://localhost:8000"  # Change if FastAPI is hosted elsewhere

# ---------------------------
# Session State Management
# ---------------------------
if "user_type" not in st.session_state:
    st.session_state.user_type = None
if "student" not in st.session_state:
    st.session_state.student = None
if "admin_id" not in st.session_state:
    st.session_state.admin_id = None

# ---------------------------
# Admin Pages
# ---------------------------
def admin_login():
    st.subheader("🔐 Admin Login")
    username = st.text_input("Username")
    password = st.text_input("Password", type="password")
    if st.button("Login"):
        res = requests.post(f"{API_URL}/admin/login", json={"username": username, "password": password})
        if res.status_code == 200:
            st.session_state.admin_id = res.json()['admin_id']
            st.session_state.user_type = "admin"
            st.success("Logged in successfully!")
        else:
            st.error("Invalid admin credentials")

def admin_dashboard():
    st.title("📂 Admin Dashboard")

    tab1, tab2, tab3, tab4 = st.tabs(["Upload CSV", "View Students", "Performance", "Generate Questions"])

    with tab1:
        st.subheader("Upload CSV File")
        file = st.file_uploader("Choose a CSV file", type="csv")
        if file and st.button("Upload"):
            res = requests.post(f"{API_URL}/admin/upload-csv", files={"file": file})
            st.success("Upload successful!" if res.ok else "Upload failed!")

    with tab2:
        st.subheader("Registered Students")
        res = requests.get(f"{API_URL}/admin/students")
        if res.ok:
            st.table(res.json())

    with tab3:
        st.subheader("Student Performance")
        res = requests.get(f"{API_URL}/admin/performance")
        if res.ok:
            st.table(res.json())

    with tab4:
        st.subheader("Generate Questions with LLaMA")
        topic = st.text_input("Enter topic")
        if st.button("Generate Questions"):
            res = requests.post(f"{API_URL}/admin/call_llama_create_questions", data={"topic": topic})
            if res.ok:
                st.success(f"{res.json().get('inserted', 0)} questions generated.")
            else:
                st.error("Failed to generate questions")

# ---------------------------
# Student Pages
# ---------------------------
def student_register():
    st.subheader("📝 Student Registration")
    name = st.text_input("Name")
    email = st.text_input("Email")
    password = st.text_input("Password", type="password")

    if st.button("Register"):
        res = requests.post(f"{API_URL}/student/register", json={
            "name": name,
            "email": email,
            "password": password
        })
        if res.status_code == 200:
            st.success("Registration successful. Please login.")
        else:
            st.error("Email already registered.")

def student_login():
    st.subheader("🔓 Student Login")
    email = st.text_input("Email")
    password = st.text_input("Password", type="password")
    if st.button("Login"):
        res = requests.post(f"{API_URL}/student/login", json={"email": email, "password": password})
        if res.status_code == 200:
            st.session_state.student = res.json()
            st.session_state.user_type = "student"
            st.success("Login successful!")
        else:
            st.error("Invalid credentials")

def student_quiz():
    st.title("🧠 Quiz Section")
    topic = st.selectbox("Choose Topic", ["Python", "Java", "DSA"])
    res = requests.get(f"{API_URL}/quiz/questions/{topic}")
    if not res.ok:
        st.error("No questions available.")
        return

    questions = res.json()
    answers = {}
    with st.form("quiz_form"):
        for q in questions:
            answers[q["qid"]] = st.radio(q["question"], q["options"], key=q["qid"])
        submitted = st.form_submit_button("Submit Quiz")

    if submitted:
        payload = {
            "student_id": st.session_state.student['student_id'],
            "topic": topic,
            "questions": [q["qid"] for q in questions],
            "answers": [answers[q["qid"]] for q in questions]
        }
        res = requests.post(f"{API_URL}/quiz/submit", json=payload)
        if res.ok:
            st.success("Quiz Submitted Successfully!")
            st.write("### 🏆 Results")
            st.json(res.json())
        else:
            st.error("Quiz submission failed.")

def student_results():
    st.title("📊 Your Results")
    sid = st.session_state.student['student_id']
    res = requests.get(f"{API_URL}/student/results/{sid}")
    if res.ok:
        st.table(res.json())
    else:
        st.error("Unable to fetch results.")

# ---------------------------
# Main App Navigation
# ---------------------------
def main():
    st.sidebar.title("🔍 Navigation")
    menu = ["Home", "Student Login", "Student Register", "Admin Login"]
    if st.session_state.user_type == "student":
        menu += ["Take Quiz", "My Results"]
    if st.session_state.user_type == "admin":
        menu += ["Admin Dashboard"]

    choice = st.sidebar.radio("Go to", menu)

    if choice == "Home":
        st.title("🎓 EdTech Platform")
        st.info("Choose a role from the left sidebar to continue.")
    elif choice == "Student Login":
        student_login()
    elif choice == "Student Register":
        student_register()
    elif choice == "Admin Login":
        admin_login()
    elif choice == "Take Quiz":
        student_quiz()
    elif choice == "My Results":
        student_results()
    elif choice == "Admin Dashboard":
        admin_dashboard()

main()
