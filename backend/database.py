import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "smartheart.db")

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS screenings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        age REAL,
        gender TEXT,
        height REAL,
        weight REAL,
        bmi REAL,
        ap_hi INTEGER,
        ap_lo INTEGER,
        cholesterol TEXT,
        gluc TEXT,
        smoke INTEGER,
        alco INTEGER,
        active INTEGER,
        risk_score REAL,
        risk_category TEXT,
        model_used TEXT
    )
    """)
    conn.commit()
    conn.close()

def save_screening(data):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
    INSERT INTO screenings (
        age, gender, height, weight, bmi, ap_hi, ap_lo,
        cholesterol, gluc, smoke, alco, active,
        risk_score, risk_category, model_used
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        data['age'], data['gender'], data['height'], data['weight'], data['bmi'],
        data['ap_hi'], data['ap_lo'], data['cholesterol'], data['gluc'],
        data['smoke'], data['alco'], data['active'],
        data['risk_score'], data['risk_category'], data['model_used']
    ))
    conn.commit()
    screening_id = cursor.lastrowid
    conn.close()
    return screening_id

def get_all_screenings():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM screenings ORDER BY created_at DESC LIMIT 50")
    rows = cursor.fetchall()
    conn.close()
    
    screenings = []
    for row in rows:
        screenings.append(dict(row))
    return screenings

if __name__ == "__main__":
    init_db()
    print("[+] Database initialized successfully.")
