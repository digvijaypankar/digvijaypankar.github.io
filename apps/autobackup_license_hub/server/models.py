"""
Central License Hub - Database Models (SQLite)
Licensing, Hardware Bindings, Telemetry Logs & UPI Payment Reconciliations
Author: Digvijay Satappa Pankar
"""

import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "licenses.db")

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    cursor = conn.cursor()

    # 1. Licenses Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS licenses (
        license_key TEXT PRIMARY KEY,
        customer_name TEXT NOT NULL,
        customer_email TEXT,
        customer_phone TEXT,
        max_seats INTEGER DEFAULT 1,
        is_active INTEGER DEFAULT 1,
        killswitch_revoked INTEGER DEFAULT 0,
        expires_at TEXT NOT NULL,
        created_at TEXT NOT NULL
    )
    """)

    # 2. Activations (Hardware Locks)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS activations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        license_key TEXT NOT NULL,
        hwid TEXT NOT NULL,
        hostname TEXT,
        os_info TEXT,
        activated_at TEXT NOT NULL,
        last_heartbeat TEXT NOT NULL,
        FOREIGN KEY (license_key) REFERENCES licenses(license_key)
    )
    """)

    # 3. Telemetry Logs
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS telemetry_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        hwid TEXT NOT NULL,
        license_key TEXT,
        action TEXT NOT NULL,
        client_ip TEXT,
        details TEXT,
        timestamp TEXT NOT NULL
    )
    """)

    # 4. UPI Bank SMS & Payments
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS payments (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        utr_number TEXT UNIQUE NOT NULL,
        amount REAL NOT NULL,
        sender_vpa_or_phone TEXT,
        bank_name TEXT,
        raw_sms TEXT,
        matched_license_key TEXT,
        status TEXT DEFAULT 'APPROVED',
        created_at TEXT NOT NULL
    )
    """)

    # Insert default demo license if empty
    cursor.execute("SELECT COUNT(*) as count FROM licenses WHERE license_key = 'DEMO-ENTP-2026-ABCD-EFGH'")
    if cursor.fetchone()['count'] == 0:
        cursor.execute("""
        INSERT INTO licenses (license_key, customer_name, customer_email, customer_phone, max_seats, is_active, killswitch_revoked, expires_at, created_at)
        VALUES ('DEMO-ENTP-2026-ABCD-EFGH', 'Compserv Enterprise Demo', 'digvijaypankar73@gmail.com', '9922193414', 5, 1, 0, '2028-12-31T23:59:59', datetime('now'))
        """)

    conn.commit()
    conn.close()

if __name__ == "__main__":
    init_db()
    print(f"Database initialized at {DB_PATH}")
