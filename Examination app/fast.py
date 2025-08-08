
from fastapi import FastAPI, UploadFile, File, HTTPException
import pandas as pd
import os
import sqlite3

app = FastAPI()

# Directory to save uploaded files
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# ---------- Helper Functions ----------

def create_connection():
    return sqlite3.connect("my_database.db")

def create_table_from_df(df: pd.DataFrame, conn):
    cursor = conn.cursor()
    columns = df.columns
    column_defs = ", ".join([f'"{col}" TEXT' for col in columns])
    table_name = "uploaded_data"
    create_query = f'CREATE TABLE IF NOT EXISTS {table_name} ({column_defs})'
    cursor.execute(create_query)

def insert_df_to_db(df: pd.DataFrame, conn):
    table_name = "uploaded_data"
    df.to_sql(table_name, conn, if_exists="append", index=False)

# ---------- CSV Upload Endpoint ----------

@app.post("/upload-csv/")
async def upload_csv(file: UploadFile = File(...)):
    if not file.filename.endswith(".csv"):
        raise HTTPException(status_code=400, detail="Only CSV files allowed")

    file_path = os.path.join(UPLOAD_DIR, file.filename)

    # Save file to disk
    with open(file_path, "wb") as buffer:
        buffer.write(await file.read())

    # Read and insert into DB
    try:
        df = pd.read_csv(file_path)
        conn = create_connection()
        create_table_from_df(df, conn)
        insert_df_to_db(df, conn)
        conn.commit()
        conn.close()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    return {"message": "File uploaded and data inserted successfully."}


