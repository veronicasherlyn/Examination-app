import streamlit as st
import pandas as pd
import sqlite3
import os

# --- Constants ---
DB_NAME = "edtech.db"
UPLOAD_DIR = "uploads"
TABLE_NAME = "dataset"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# --- Hardcoded user credentials ---
users_db = {
    "admin": {"password": "admin123"},
    "john": {"password": "john123"},
}

# --- Session State ---
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "username" not in st.session_state:
    st.session_state.username = ""

# --- DB helper functions ---
def create_connection():
    conn = sqlite3.connect(DB_NAME)
    return conn

def create_table_from_df(df: pd.DataFrame, conn):
    columns = ", ".join([f'"{col}" TEXT' for col in df.columns])
    create_query = f'CREATE TABLE IF NOT EXISTS {TABLE_NAME} ({columns})'
    conn.execute(create_query)

def insert_df_to_db(df: pd.DataFrame, conn):
    df.to_sql(TABLE_NAME, conn, if_exists="append", index=False)

# --- Login Page ---
def login_page():
    st.title("🔐 Login")
    st.markdown("Please log in to upload a CSV.")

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

# --- CSV Upload Page ---
def upload_csv_page():
    st.title("📤 Upload CSV to SQLite Database (`edtech.db`)")
    uploaded_file = st.file_uploader("Choose a CSV file", type=["csv"])

    if uploaded_file:
        if not uploaded_file.name.endswith(".csv"):
            st.error("❌ Only CSV files are allowed!")
        else:
            file_path = os.path.join(UPLOAD_DIR, uploaded_file.name)
            with open(file_path, "wb") as f:
                f.write(uploaded_file.getbuffer())

            st.success(f"✅ File '{uploaded_file.name}' uploaded successfully.")

            try:
                df = pd.read_csv(file_path)
                st.write("📊 CSV Preview:")
                st.dataframe(df)

                conn = create_connection()
                create_table_from_df(df, conn)
                insert_df_to_db(df, conn)
                conn.commit()
                conn.close()

                st.success("✅ Data inserted into the 'dataset' table in edtech.db")
            except Exception as e:
                st.error(f"❌ Error while processing: {e}")

# --- Main Flow ---
if st.session_state.logged_in:
    st.sidebar.success(f"Logged in as: {st.session_state.username}")
    if st.sidebar.button("Logout"):
        st.session_state.logged_in = False
        st.session_state.username = ""
        st.experimental_rerun()
    upload_csv_page()
else:
    login_page()
