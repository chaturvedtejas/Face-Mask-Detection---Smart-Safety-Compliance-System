"""Saves results in SQLite. Times are local time."""
import sqlite3
from contextlib import closing
from datetime import datetime


class LogBook:
    def __init__(self, path):
        self.path = str(path)
        with closing(self._open()) as conn, conn:
            conn.execute("""CREATE TABLE IF NOT EXISTS logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, mask_status TEXT NOT NULL,
                confidence REAL NOT NULL, timestamp TEXT NOT NULL)""")

    def _open(self):
        conn = sqlite3.connect(self.path, timeout=10)
        conn.row_factory = sqlite3.Row
        return conn

    def add(self, name, mask_status, confidence, when=None):
        with closing(self._open()) as conn, conn:
            conn.execute("INSERT INTO logs (name, mask_status, confidence, timestamp) VALUES (?, ?, ?, ?)",
                         (name, mask_status, round(confidence, 4), f"{when or datetime.now():%Y-%m-%d %H:%M:%S}"))

    def latest(self, limit=100, person=""):
        # instr() looks for the plain text, so % and _ in a search have no special meaning.
        with closing(self._open()) as conn:
            rows = conn.execute("SELECT * FROM logs WHERE instr(lower(name), lower(?)) OR ? = '' "
                                "ORDER BY id DESC LIMIT ?", (person, person, limit)).fetchall()
        return [dict(row) for row in rows]

    def stats(self):
        with closing(self._open()) as conn:
            by_status = dict(conn.execute("SELECT mask_status, COUNT(*) FROM logs GROUP BY mask_status").fetchall())
            by_hour = dict(conn.execute(
                "SELECT strftime('%H:00', timestamp) AS hour, COUNT(*) FROM logs WHERE mask_status != 'Proper Mask' "
                "AND timestamp >= ? GROUP BY hour ORDER BY hour", (f"{datetime.now():%Y-%m-%d}",)).fetchall())
        total = sum(by_status.values())
        proper = by_status.get("Proper Mask", 0)
        return {"total": total, "violations": total - proper, "distribution": by_status, "hourly_trends": by_hour,
                "compliance": round(100 * proper / total, 1) if total else None}
