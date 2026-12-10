"""SQLite transaction log and rolling-history queries."""
import os
import sqlite3
from contextlib import contextmanager
from datetime import UTC, datetime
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
        db.execute("""CREATE TABLE IF NOT EXISTS analyst_reviews (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          transaction_id INTEGER NOT NULL,
          outcome TEXT NOT NULL CHECK(outcome IN ('CONFIRMED_FRAUD','CLEARED','OTP_VERIFIED')),
          note TEXT NOT NULL DEFAULT '',
          created_at TEXT NOT NULL,
          FOREIGN KEY(transaction_id) REFERENCES transactions(id))""")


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


def open_cases(limit: int = 100):
    """Return flagged events with their latest analyst disposition, if any."""
    with connect() as db:
        rows = db.execute("""SELECT t.*, t.id AS transaction_id,
          r.outcome AS review_outcome, r.note AS review_note, r.created_at AS reviewed_at,
          CASE WHEN r.id IS NULL THEN 'OPEN' ELSE 'REVIEWED' END AS case_status
          FROM transactions AS t
          LEFT JOIN analyst_reviews AS r ON r.id=(
            SELECT MAX(id) FROM analyst_reviews WHERE transaction_id=t.id)
          WHERE t.action IN ('FLAG_FOR_OTP','BLOCK')
          ORDER BY t.id DESC LIMIT ?""", (limit,)).fetchall()
    return [dict(row) for row in rows]


def record_review(transaction_id: int, outcome: str, note: str = ""):
    """Append an analyst decision; dispositions are retained as an audit trail."""
    with connect() as db:
        transaction = db.execute(
            "SELECT action FROM transactions WHERE id=?", (transaction_id,)
        ).fetchone()
        if transaction is None or transaction["action"] not in {"FLAG_FOR_OTP", "BLOCK"}:
            raise LookupError("Flagged transaction not found")
        created_at = datetime.now(UTC).isoformat()
        cursor = db.execute("""INSERT INTO analyst_reviews
          (transaction_id,outcome,note,created_at) VALUES(?,?,?,?)""",
          (transaction_id, outcome, note, created_at))
        return {"review_id": cursor.lastrowid, "transaction_id": transaction_id,
                "outcome": outcome, "note": note, "created_at": created_at}


def review_history(transaction_id: int):
    """Return every analyst disposition for one flagged transaction, oldest first."""
    with connect() as db:
        transaction = db.execute(
            "SELECT id FROM transactions WHERE id=? AND action IN ('FLAG_FOR_OTP','BLOCK')",
            (transaction_id,),
        ).fetchone()
        if transaction is None:
            raise LookupError("Flagged transaction not found")
        rows = db.execute(
            "SELECT id AS review_id, transaction_id, outcome, note, created_at "
            "FROM analyst_reviews WHERE transaction_id=? ORDER BY id ASC",
            (transaction_id,),
        ).fetchall()
    return [dict(row) for row in rows]
