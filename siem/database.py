"""
Database setup for the SIEM.
Creates SQLite tables for logs and alerts.

Think of this like: Creating filing cabinets to store security records.
"""

import sqlite3
import os

DB_PATH = "siem/siem.db"


def get_connection():
    """Create a connection to SQLite database."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # Return rows as dictionaries
    return conn


def create_tables():
    """Create the logs and alerts tables if they don't exist."""
    conn = get_connection()
    cursor = conn.cursor()

    # Table 1: Raw logs (what the syslog server receives)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            host TEXT NOT NULL,
            service TEXT NOT NULL,
            message TEXT NOT NULL,
            received_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Table 2: Alerts (what detection rules trigger)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS alerts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            rule_name TEXT NOT NULL,
            severity TEXT NOT NULL,
            log_message TEXT NOT NULL,
            detected_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    conn.close()
    print("[DB] Tables created successfully")


def insert_log(timestamp, host, service, message):
    """Insert a log message into the logs table."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO logs (timestamp, host, service, message) VALUES (?, ?, ?, ?)",
        (timestamp, host, service, message)
    )
    conn.commit()
    conn.close()


def insert_alert(timestamp, rule_name, severity, log_message):
    """Insert an alert into the alerts table."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO alerts (timestamp, rule_name, severity, log_message) VALUES (?, ?, ?, ?)",
        (timestamp, rule_name, severity, log_message)
    )
    conn.commit()
    conn.close()


def get_recent_logs(limit=50):
    """Fetch the most recent logs from the database."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM logs ORDER BY id DESC LIMIT ?", (limit,))
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_recent_alerts(limit=20):
    """Fetch the most recent alerts from the database."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM alerts ORDER BY id DESC LIMIT ?", (limit,))
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_alert_stats():
    """Count alerts by rule type."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT rule_name, COUNT(*) as count FROM alerts GROUP BY rule_name")
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


if __name__ == "__main__":
    create_tables()
