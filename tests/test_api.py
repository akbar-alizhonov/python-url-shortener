import sqlite3

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.db import sqlite


@pytest.fixture(autouse=True)
def temp_db(monkeypatch):
    conn = sqlite3.connect(":memory:", check_same_thread=False)
    conn.row_factory = sqlite3.Row

    sqlite.conn = conn
    sqlite.init_db()

    monkeypatch.setattr(sqlite, "connect", lambda *args, **kwargs: None)
    monkeypatch.setattr(sqlite, "disconnect", lambda *args, **kwargs: None)

    yield

    conn.close()
    sqlite.conn = None


def test_health():
    with TestClient(app) as client:
        r = client.get("/url/health")
        assert r.status_code == 200
        assert r.json() == {"status": "ok"}


def test_shorten_and_redirect():
    with TestClient(app) as client:
        r = client.post("/url/shorten", params={"url": "https://example.com/abc?x=1"})
        assert r.status_code == 201
        data = r.json()

        assert data["code"]
        assert data["long_url"] == "https://example.com/abc?x=1"
        assert data["short_url"].endswith("/" + data["code"])

        rr = client.get(f"/url/{data['code']}", follow_redirects=False)
        assert rr.status_code == 302
        assert rr.headers["location"] == "https://example.com/abc?x=1"


def test_shorten_invalid_url():
    with TestClient(app) as client:
        r = client.post("/url/shorten", params={"url": "ftp://example.com"})
        assert r.status_code == 422


def test_custom_code_conflict():
    with TestClient(app) as client:
        r1 = client.post("/url/shorten", params={"url": "https://example.com", "custom_code": "ex"})
        assert r1.status_code == 201

        r2 = client.post("/url/shorten", params={"url": "https://example.com/2", "custom_code": "ex"})
        assert r2.status_code == 409


def test_not_found_code():
    with TestClient(app) as client:
        r = client.get("/url/unknown", follow_redirects=False)
        assert r.status_code == 404


def test_update_and_delete_bonus():
    with TestClient(app) as client:
        r = client.post("/url/shorten", params={"url": "https://example.com", "custom_code": "ex"})
        assert r.status_code == 201

        u = client.put("/url/ex", params={"url": "https://example.com/new"})
        assert u.status_code == 200

        rr = client.get("/url/ex", follow_redirects=False)
        assert rr.status_code == 302
        assert rr.headers["location"] == "https://example.com/new"

        d = client.delete("/url/ex")
        assert d.status_code == 200

        rr2 = client.get("/url/ex", follow_redirects=False)
        assert rr2.status_code == 404
