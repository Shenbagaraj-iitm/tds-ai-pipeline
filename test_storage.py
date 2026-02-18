import sqlite3
import json
from datetime import datetime

conn = sqlite3.connect("pipeline.db")
conn.execute("""
CREATE TABLE IF NOT EXISTS results (
    id INTEGER PRIMARY KEY,
    original TEXT,
    analysis TEXT,
    sentiment TEXT,
    timestamp TEXT
)
""")
data = {"original": "test", "analysis": "good", "sentiment": "balanced"}
conn.execute("INSERT INTO results (original, analysis, sentiment, timestamp) VALUES (?, ?, ?, ?)",
             (data["original"], data["analysis"], data["sentiment"], datetime.utcnow().isoformat()))
conn.commit()
print("Stored! Check: SELECT * FROM results;")
