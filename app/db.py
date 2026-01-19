import sqlite3

DB_PATH = "tickets.db"

def get_db():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

db = get_db()

db.execute("""
CREATE TABLE IF NOT EXISTS tickets (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ticket_id TEXT,
    category TEXT,
    decision TEXT,
    confidence REAL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
""")
db.commit()


def store_ticket(ticket_id, category, decision, confidence):
    try:
        db.execute(
            "INSERT INTO tickets (ticket_id, category, decision, confidence) VALUES (?, ?, ?, ?)",
            (ticket_id, category, decision, confidence)
        )
        db.commit()

        db.execute("""
        DELETE FROM tickets
        WHERE id NOT IN (
            SELECT id FROM tickets
            ORDER BY created_at DESC
            LIMIT 20
        )
        """)
        db.commit()
    except sqlite3.Error:
        pass




def fetch_recent_tickets():
    return db.execute("SELECT * FROM tickets ORDER BY created_at DESC LIMIT 20").fetchall()
