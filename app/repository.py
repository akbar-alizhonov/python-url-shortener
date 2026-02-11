import sqlite3
from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class Link:
    code: str
    url: str
    created_at: str
    hits: int


class LinkRepository:
    def __init__(self, conn: sqlite3.Connection):
        self.conn = conn

    def get(self, code: str) -> Optional[Link]:
        row = self.conn.execute(
            "SELECT code, url, created_at, hits FROM links WHERE code = ?",
            (code,),
        ).fetchone()
        if row is None:
            return None
        return Link(code=row["code"], url=row["url"], created_at=row["created_at"], hits=row["hits"])

    def insert(self, code: str, url: str, created_at: str) -> None:
        self.conn.execute(
            "INSERT INTO links(code, url, created_at) VALUES (?, ?, ?)",
            (code, url, created_at),
        )
        self.conn.commit()

    def increment_hits(self, code: str) -> None:
        self.conn.execute("UPDATE links SET hits = hits + 1 WHERE code = ?", (code,))
        self.conn.commit()

    def update_url(self, code: str, url: str) -> bool:
        cur = self.conn.execute("UPDATE links SET url = ? WHERE code = ?", (url, code))
        self.conn.commit()
        return cur.rowcount > 0

    def delete(self, code: str) -> bool:
        cur = self.conn.execute("DELETE FROM links WHERE code = ?", (code,))
        self.conn.commit()
        return cur.rowcount > 0

    def exists(self, code: str) -> bool:
        row = self.conn.execute("SELECT 1 FROM links WHERE code = ? LIMIT 1", (code,)).fetchone()
        return row is not None
