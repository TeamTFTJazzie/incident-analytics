"""SQLite storage for parsed log entries."""
import sqlite3
import logging
from analyzer.models import LogEntry

logger = logging.getLogger(__name__)

CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS log_entries (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp TEXT NOT NULL,
    level TEXT NOT NULL,
    endpoint TEXT NOT NULL,
    status_code INTEGER NOT NULL,
    response_time_ms INTEGER NOT NULL,
    raw_line TEXT,
    date_only TEXT NOT NULL
)
"""

CREATE_INDEX_SQL = """
CREATE INDEX IF NOT EXISTS idx_endpoint_status
ON log_entries (endpoint, status_code)
"""


class LogDatabase:
    """Manages SQLite storage for parsed log data."""

    def __init__(self, db_path: str = "incidents.db"):
        self.conn = sqlite3.connect(db_path)
        self.conn.row_factory = sqlite3.Row
        self._setup()

    def _setup(self):
        cursor = self.conn.cursor()
        cursor.execute(CREATE_TABLE_SQL)
        cursor.execute(CREATE_INDEX_SQL)
        self.conn.commit()

    def insert_entries(self, entries: list[LogEntry]):
        cursor = self.conn.cursor()
        data = [
            (e.timestamp.isoformat(), e.level, e.endpoint, e.status_code,
             e.response_time_ms, e.raw_line, e.timestamp.strftime("%Y-%m-%d"))
            for e in entries
        ]
        cursor.executemany(
            """INSERT INTO log_entries
            (timestamp, level, endpoint, status_code, response_time_ms, raw_line, date_only)
            VALUES (?, ?, ?, ?, ?, ?, ?)""",
            data
        )
        self.conn.commit()
        logger.info("Inserted %d entries", len(entries))

    def query(self, sql: str, params: tuple = ()) -> list:
        cursor = self.conn.cursor()
        cursor.execute(sql, params)
        return cursor.fetchall()

    def close(self):
        self.conn.close()
