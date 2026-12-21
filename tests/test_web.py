"""Tests for app/web.py. Flask's test client calls the endpoints without starting a server."""

import pytest

from app.web import app


@pytest.fixture
def client():
    return app.test_client()


def test_health(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.get_json() == {"status": "ok"}


def test_version_defaults(client, monkeypatch):
    monkeypatch.delenv("APP_VERSION", raising=False)
    monkeypatch.delenv("GIT_SHA", raising=False)
    assert client.get("/version").get_json()["version"] == "dev"


def test_version_reads_build_values(client, monkeypatch):
    monkeypatch.setenv("APP_VERSION", "1.4.3")
    monkeypatch.setenv("GIT_SHA", "abc1234")
    body = client.get("/version").get_json()
    assert body["version"] == "1.4.3"
    assert body["commit"] == "abc1234"


def test_home_page_shows_build(client, monkeypatch):
    monkeypatch.setenv("APP_VERSION", "1.4.3")
    monkeypatch.setenv("APP_ENV", "staging")
    resp = client.get("/")
    assert resp.status_code == 200
    page = resp.get_data(as_text=True)
    assert "1.4.3" in page
    assert "staging" in page


def test_bump_endpoint(client):
    body = client.get("/bump?v=1.4.2&part=minor").get_json()
    assert body["result"] == "1.5.0"


def test_bump_bad_version_is_400(client):
    resp = client.get("/bump?v=1.4")
    assert resp.status_code == 400
    assert "not a valid version" in resp.get_json()["error"]
