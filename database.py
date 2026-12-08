import sqlite3
from pathlib import Path

DB_PATH = Path(file).parent / “gifts.db”

def get_connection():
connection = sqlite3.connect(DB_PATH)
connection.row_factory = sqlite3.Row
return connection

def initialize_database():
with get_connection() as db:
db.execute(”””
CREATE TABLE IF NOT EXISTS gifts (
id INTEGER PRIMARY KEY AUTOINCREMENT,
collection TEXT NOT NULL,
model TEXT NOT NULL,
backdrop TEXT NOT NULL,
symbol TEXT NOT NULL,
number TEXT,
price REAL,
marketplace TEXT,
url TEXT,
external_id TEXT,
updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
UNIQUE(marketplace, external_id)
)
“””)

    db.execute("""
        CREATE INDEX IF NOT EXISTS idx_gift_features
        ON gifts(collection, model, backdrop, symbol)
    """)
    db.commit()

def save_gift(gift):
with get_connection() as db:
db.execute(”””
INSERT INTO gifts (
collection, model, backdrop, symbol,
number, price, marketplace, url, external_id
)
VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
ON CONFLICT(marketplace, external_id)
DO UPDATE SET
price = excluded.price,
url = excluded.url,
updated_at = CURRENT_TIMESTAMP
“””, (
gift.get(“collection”),
gift.get(“model”),
gift.get(“backdrop”),
gift.get(“symbol”),
gift.get(“number”),
gift.get(“price”),
gift.get(“marketplace”),
gift.get(“url”),
gift.get(“external_id”)
))

    db.commit()

def get_all_gifts():
with get_connection() as db:
rows = db.execute(
“SELECT * FROM gifts”
).fetchall()

    return [dict(row) for row in rows]

def get_gift_count():
with get_connection() as db:
return db.execute(
“SELECT COUNT(*) FROM gifts”
).fetchone()[0]

def clear_database():
with get_connection() as db:
db.execute(“DELETE FROM gifts”)
db.commit()
