import os
import sqlite3
from datetime import datetime


class ClientMemoryVault:
    """Isolated per-client SQLite memory vault so Client A data never leaks into Client B."""

    def __init__(self, db_path: str = "data/twin_memory.db"):
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS turns (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    client_id TEXT NOT NULL,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    risk_level TEXT DEFAULT 'GREEN',
                    created_at TEXT NOT NULL
                )
                """
            )

    def save_turn(self, client_id: str, role: str, content: str, risk_level: str = "GREEN"):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                "INSERT INTO turns (client_id, role, content, risk_level, created_at) VALUES (?, ?, ?, ?, ?)",
                (client_id, role, content, risk_level, datetime.now().isoformat()),
            )

    def get_recent_turns(self, client_id: str, limit: int = 10) -> list:
        with sqlite3.connect(self.db_path) as conn:
            rows = conn.execute(
                "SELECT role, content FROM turns WHERE client_id = ? ORDER BY id DESC LIMIT ?",
                (client_id, limit),
            ).fetchall()
        rows.reverse()
        return [{"role": r[0], "content": r[1]} for r in rows]
