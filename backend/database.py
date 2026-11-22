"""
SQLite Database module for storing plant disease identification history and statistics.
"""

import sqlite3
import os
from datetime import datetime
from typing import List, Dict, Any, Optional

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "scans_history.db")


def get_connection():
    """Create and return a database connection with dict-like row factory."""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Initialize database tables."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS scan_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            filename TEXT NOT NULL,
            image_url TEXT NOT NULL,
            predicted_class TEXT NOT NULL,
            plant_name TEXT NOT NULL,
            condition TEXT NOT NULL,
            category TEXT NOT NULL,
            confidence REAL NOT NULL,
            is_healthy INTEGER NOT NULL,
            top3_json TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()


def save_scan(
    filename: str,
    image_url: str,
    predicted_class: str,
    plant_name: str,
    condition: str,
    category: str,
    confidence: float,
    is_healthy: bool,
    top3_json: str
) -> int:
    """Save a scan record to the database and return record id."""
    conn = get_connection()
    cursor = conn.cursor()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute("""
        INSERT INTO scan_history (
            timestamp, filename, image_url, predicted_class,
            plant_name, condition, category, confidence, is_healthy, top3_json
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        now, filename, image_url, predicted_class,
        plant_name, condition, category, confidence, 1 if is_healthy else 0, top3_json
    ))
    scan_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return scan_id


def get_all_scans(limit: int = 50) -> List[Dict[str, Any]]:
    """Retrieve history of scans ordered by most recent."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT * FROM scan_history ORDER BY id DESC LIMIT ?
    """, (limit,))
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_scan_by_id(scan_id: int) -> Optional[Dict[str, Any]]:
    """Retrieve a single scan record by ID."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM scan_history WHERE id = ?", (scan_id,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None


def delete_scan(scan_id: int) -> bool:
    """Delete a scan record from history."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM scan_history WHERE id = ?", (scan_id,))
    deleted = cursor.rowcount > 0
    conn.commit()
    conn.close()
    return deleted


def get_stats() -> Dict[str, Any]:
    """Retrieve summary scan statistics."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) as total FROM scan_history")
    total = cursor.fetchone()["total"]
    
    cursor.execute("SELECT COUNT(*) as healthy FROM scan_history WHERE is_healthy = 1")
    healthy = cursor.fetchone()["healthy"]
    
    cursor.execute("SELECT COUNT(*) as diseased FROM scan_history WHERE is_healthy = 0")
    diseased = cursor.fetchone()["diseased"]
    
    cursor.execute("""
        SELECT predicted_class, COUNT(*) as count 
        FROM scan_history 
        GROUP BY predicted_class 
        ORDER BY count DESC 
        LIMIT 5
    """)
    top_detected = [dict(r) for r in cursor.fetchall()]
    
    conn.close()
    return {
        "total_scans": total,
        "healthy_scans": healthy,
        "diseased_scans": diseased,
        "top_detected": top_detected
    }


# Auto-initialize on import
init_db()
