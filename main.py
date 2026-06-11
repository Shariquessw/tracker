import sqlite3
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class RunData(BaseModel):
    distance_km: float
    time_minutes: float
    pace_min_per_km: float
    calories_burned: float
    date: str

# --- 1. DATABASE SETUP ---
# This function runs once when the server starts. 
# It creates a file called 'runs.db' and sets up the table structure.
def init_db():
    conn = sqlite3.connect("runs.db")
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS runs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            distance_km REAL,
            time_minutes REAL,
            pace_min_per_km REAL,
            calories_burned REAL,
            date TEXT
        )
    ''')
    conn.commit()
    conn.close()

# Initialize the database immediately
init_db()

# --- 2. SAVE DATA (POST) ---
@app.post("/runs/")
async def save_run(run: RunData):
    conn = sqlite3.connect("runs.db")
    cursor = conn.cursor()
    
    # Insert the incoming JS data into our permanent SQL database
    cursor.execute('''
        INSERT INTO runs (distance_km, time_minutes, pace_min_per_km, calories_burned, date)
        VALUES (?, ?, ?, ?, ?)
    ''', (run.distance_km, run.time_minutes, run.pace_min_per_km, run.calories_burned, run.date))
    
    conn.commit()
    conn.close()
    return {"message": "Run saved permanently to SQLite!", "data": run}

# --- 3. RETRIEVE DATA (GET) ---
@app.get("/runs/")
async def get_all_runs():
    conn = sqlite3.connect("runs.db")
    cursor = conn.cursor()
    
    # Fetch all saved runs from the database
    cursor.execute("SELECT distance_km, time_minutes, pace_min_per_km, calories_burned, date FROM runs")
    rows = cursor.fetchall()
    conn.close()
    
    # Package the SQL data back into a clean list to send to your frontend
    saved_runs = []
    for row in rows:
        saved_runs.append({
            "distance_km": row[0],
            "time_minutes": row[1],
            "pace_min_per_km": row[2],
            "calories_burned": row[3],
            "date": row[4]
        })
    return saved_runs