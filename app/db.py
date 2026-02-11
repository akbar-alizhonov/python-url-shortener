import sqlite3
from pathlib import Path
from typing import Iterator

from app.exceptions import SqliteDatabaseError

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS links (
  code TEXT PRIMARY KEY,
  url TEXT NOT NULL,
  created_at TEXT NOT NULL,
  hits INTEGER NOT NULL DEFAULT 0
);

CREATE INDEX IF NOT EXISTS idx_links_created_at ON links(created_at);
"""


class Sqlite:
    def __init__(self) -> None:
        self.conn = None

    def ensure_parent_dir(self, db_path: str) -> None:
        parent = Path(db_path).expanduser().resolve().parent
        parent.mkdir(parents=True, exist_ok=True)

    def connect(self, db_path: str):
        self.ensure_parent_dir(db_path)
        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row

    def init_db(self) -> None:
        if self.conn is None:
            raise SqliteDatabaseError("Database not initialized")

        self.conn.executescript(SCHEMA_SQL)
        self.conn.commit()

    def disconnect(self) -> None:
        if self.conn is not None:
            self.conn.close()

    def get_conn(self) -> sqlite3.Connection:
        return self.conn

sqlite = Sqlite()


def get_db_connection() -> Iterator[sqlite3.Connection]:
    conn = sqlite.get_conn()
    try:
        yield conn
    except Exception:
        conn.rollback()
        raise