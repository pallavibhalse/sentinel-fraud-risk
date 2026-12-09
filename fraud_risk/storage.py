"""SQLite transaction log and rolling-history queries."""
import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path

DB_PATH = os.getenv("FRAUD_DB_PATH", "data/transactions.db")


@contextmanager
def connect():
    Path(DB_PATH).parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


def init_db():
    with connect() as db:
        db.execute("""CREATE TABLE IF NOT EXISTS transactions (
          id INTEGER PRIMARY KEY AUTOINCREMENT, user_id TEXT NOT NULL, timestamp TEXT NOT NULL,
          amount REAL NOT NULL, merchant_category TEXT NOT NULL, distance_from_home_km REAL NOT NULL,
          risk_score REAL NOT NULL, action TEXT NOT NULL, reasons TEXT NOT NULL)""")


def recent_for_user(user_id: str, since: str, limit: int = 5000):
    with connect() as db:
        rows = db.execute("SELECT timestamp,amount FROM transactions WHERE user_id=? AND datetime(timestamp)>=datetime(?) ORDER BY datetime(timestamp) DESC LIMIT ?",
                          (user_id, since, limit)).fetchall()
    return [dict(row) for row in rows]


def log_transaction(item: dict):
    with connect() as db:
        cursor = db.execute("""INSERT INTO transactions(user_id,timestamp,amount,merchant_category,
          distance_from_home_km,risk_score,action,reasons) VALUES(?,?,?,?,?,?,?,?)""",
          (item["user_id"], item["timestamp"], item["amount"], item["merchant_category"],
           item["distance_from_home_km"], item["risk_score"], item["action"], item["reasons"]))
        return cursor.lastrowid


def recent_transactions(limit: int = 100):
    with connect() as db:
        rows = db.execute("SELECT * FROM transactions ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
    return [dict(row) for row in rows]
