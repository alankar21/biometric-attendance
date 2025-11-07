from fastapi import FastAPI, Form, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from datetime import datetime
import random
import sqlite3

app = FastAPI(title="Biometric Attendance System")

# Allow frontend to access backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"]
)

# Database setup
conn = sqlite3.connect("database.db", check_same_thread=False)
cursor = conn.cursor()
cursor.execute("""
CREATE TABLE IF NOT EXISTS attendance (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    timestamp TEXT
)
""")
conn.commit()

# Simulated user face database (mock)
SIMULATED_DB = {}

# ---------------------------
# Enrollment endpoint
# ---------------------------
@app.post("/enroll")
async def enroll(user_id: str = Form(...), file: UploadFile = File(...)):
    # Mock: store user_id as key and random "face encoding" as value
    SIMULATED_DB[user_id] = [random.randint(1000, 9999) for _ in range(4)]
    return {"message": f"User {user_id} enrolled successfully!"}

# ---------------------------
# Clock-in endpoint
# ---------------------------
@app.post("/clock-in")
async def clock_in(file: UploadFile = File(...)):
    # Mock: randomly match with existing user
    if not SIMULATED_DB:
        return JSONResponse(content={"message": "No users enrolled!"}, status_code=400)

    user_id = random.choice(list(SIMULATED_DB.keys()))
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute("INSERT INTO attendance (name, timestamp) VALUES (?, ?)", (user_id, timestamp))
    conn.commit()
    return {"message": f"Attendance marked for {user_id} at {timestamp}"}

# ---------------------------
# Get attendance records
# ---------------------------
@app.get("/records")
def get_records():
    cursor.execute("SELECT * FROM attendance")
    rows = cursor.fetchall()
    return {"records": rows}

# ---------------------------
# Reset attendance
# ---------------------------
@app.post("/reset")
def reset_attendance():
    cursor.execute("DELETE FROM attendance")
    conn.commit()
    SIMULATED_DB.clear()
    return {"message": "All attendance records have been reset!"}
 
from fastapi.responses import FileResponse
import os

# Path to your frontend folder
FRONTEND_DIR = os.path.join(os.path.dirname(__file__), "../frontend")

@app.get("/")
def read_root():
    index_path = os.path.join(FRONTEND_DIR, "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return {"message": "Frontend not found"}

# Serve static frontend files (JS, CSS, images)
from fastapi.staticfiles import StaticFiles
app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")
