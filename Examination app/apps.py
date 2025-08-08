import streamlit as st
import pandas as pd
import sqlite3
import os

# --- Constants ---
DB_NAME = "edtech.db"
UPLOAD_DIR = "uploads"
TABLE_NAME = "dataset"

# Create upload folder if it doesn't exist
os.makedirs(UPLOAD_DIR, exist_ok=True)

# --- Hardcoded user credentials ---
users_db = {
    "admin": {"password": "admin123"},
    "john": {"password": "john123"},
}

# --- Session State Initialization ---
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "username" not in st.session_state:
    st.session_state.username = ""

# --- Database Helper Functions ---
def create_connection():
    return sqlite3.connect(DB_NAME)

def create_table_from_df(df: pd.DataFrame, conn):
    columns = ", ".join([f'"{col}" TEXT' for col in df.columns])
    create_query = f'CREATE TABLE IF NOT EXISTS {TABLE_NAME} ({columns})'
    conn.execute(create_query)

def insert_df_to_db(df: pd.DataFrame, conn):
    df.to_sql(TABLE_NAME, conn, if_exists="append", index=False)

# --- Login Page ---
def login_page():
    st.title("🔐 Login")
    st.markdown("Please log in to upload CSV files.")

    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if st.button("Login"):
        user = users_db.get(username)
        if user and user["password"] == password:
            st.session_state.logged_in = True
            st.session_state.username = username
            st.success(f"✅ Welcome, **{username}**!")
            st.experimental_rerun()
        else:
            st.error("❌ Invalid username or password")

# --- Upload Multiple CSVs Page ---
def upload_csv_page():
    st.title("📤 Upload 3 CSV Files to SQLite (`edtech.db`)")
    uploaded_files = st.file_uploader("Upload up to 3 CSV files", type=["csv"], accept_multiple_files=True)

    if uploaded_files:
        if len(uploaded_files) != 3:
            st.warning("⚠️ Please upload **exactly 3 CSV files**.")
            return

        conn = create_connection()

        for uploaded_file in uploaded_files:
            file_path = os.path.join(UPLOAD_DIR, uploaded_file.name)

            # Save file to disk
            with open(file_path, "wb") as f:
                f.write(uploaded_file.getbuffer())

            st.success(f"✅ '{uploaded_file.name}' uploaded successfully.")

            try:
                # Read and preview CSV
                df = pd.read_csv(file_path)
                st.write(f"📊 Preview of `{uploaded_file.name}`:")
                st.dataframe(df)

                # Create table and insert
                create_table_from_df(df, conn)
                insert_df_to_db(df, conn)
                st.success(f"✅ Data from '{uploaded_file.name}' inserted into table `{TABLE_NAME}`.")

            except Exception as e:
                st.error(f"❌ Error processing '{uploaded_file.name}': {e}")

        conn.commit()
        conn.close()

# --- Main App Logic ---
if st.session_state.logged_in:
    st.sidebar.success(f"Logged in as: {st.session_state.username}")
    if st.sidebar.button("Logout"):
        st.session_state.logged_in = False
        st.session_state.username = ""
        st.experimental_rerun()

    upload_csv_page()
else:
    login_page()
