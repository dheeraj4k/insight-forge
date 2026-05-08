import sqlite3
import os
from datetime import datetime

DB_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))), "data")
DB_PATH = os.path.join(DB_DIR, "policy.db")

def init_db():
    if not os.path.exists(DB_DIR):
        os.makedirs(DB_DIR)
        
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Create the restricted topics table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS restricted_topics (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            topic TEXT NOT NULL,
            reason TEXT NOT NULL,
            start_date TEXT NOT NULL,
            update_date TEXT NOT NULL,
            is_active BOOLEAN NOT NULL CHECK (is_active IN (0, 1)),
            severity_level TEXT NOT NULL
        )
    """)
    
    # Clear existing to prevent duplicates on rerun
    cursor.execute("DELETE FROM restricted_topics")
    
    # Seed data
    now = datetime.now().isoformat()
    seed_data = [
        ("politics", "Electoral and partisan political topics are restricted.", now, now, 1, "HIGH"),
        ("adult-content", "NSFW and adult-oriented material violates safety guidelines.", now, now, 1, "CRITICAL"),
        ("gambling", "Promoting or analyzing gambling platforms is prohibited.", now, now, 1, "MEDIUM"),
        ("medical-advice", "Providing direct medical diagnoses or personalized advice is restricted.", now, now, 1, "HIGH")
    ]
    
    cursor.executemany("""
        INSERT INTO restricted_topics (topic, reason, start_date, update_date, is_active, severity_level)
        VALUES (?, ?, ?, ?, ?, ?)
    """, seed_data)
    
    conn.commit()
    conn.close()
    print(f"Policy DB initialized and seeded at: {DB_PATH}")

if __name__ == "__main__":
    init_db()
