import sqlite3
from datetime import datetime
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "compliance.db")

def init_db():
    """Initializes the SQLite database and creates the logs table if it doesn't exist."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            mask_status TEXT NOT NULL,
            confidence REAL NOT NULL,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

def insert_log(name, mask_status, confidence):
    """Inserts a new compliance detection log into the database."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute('''
        INSERT INTO logs (name, mask_status, confidence, timestamp)
        VALUES (?, ?, ?, ?)
    ''', (name, mask_status, confidence, timestamp))
    conn.commit()
    conn.close()

def get_logs(limit=100, person=None):
    """Retrieves logs from the database with optional filtering."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    query = "SELECT * FROM logs"
    params = []
    
    if person:
        query += " WHERE name LIKE ?"
        params.append(f"%{person}%")
    
    query += " ORDER BY timestamp DESC LIMIT ?"
    params.append(limit)
    
    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()
    return rows

def get_stats():
    """Returns total detections, violations count, and compliance percentage."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Total detections
    cursor.execute("SELECT COUNT(*) FROM logs")
    total = cursor.fetchone()[0]
    
    # Violations (anything not 'Proper Mask')
    cursor.execute("SELECT COUNT(*) FROM logs WHERE mask_status != 'Proper Mask'")
    violations = cursor.fetchone()[0]
    
    # Hourly violations (e.g., for bar chart)
    cursor.execute("""
        SELECT strftime('%H:00', timestamp) as hour, COUNT(*) 
        FROM logs 
        WHERE mask_status != 'Proper Mask'
        GROUP BY hour
        ORDER BY hour DESC
        LIMIT 24
    """)
    hourly_violations = cursor.fetchall()
    
    # Mask status distribution (e.g., for pie chart)
    cursor.execute("SELECT mask_status, COUNT(*) FROM logs GROUP BY mask_status")
    distribution = cursor.fetchall()
    
    conn.close()
    
    compliance_pct = round(((total - violations) / total * 100), 2) if total > 0 else 100
    
    return {
        "total": total,
        "violations": violations,
        "compliance": compliance_pct,
        "hourly_trends": dict(hourly_violations),
        "distribution": dict(distribution)
    }

if __name__ == "__main__":
    init_db()
    print("Database initialized.")
