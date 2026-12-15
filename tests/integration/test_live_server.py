"""Integration tests against a real running server (the Docker container in
the build pipeline, or the EC2 instance in the release pipeline).

Skipped unless BASE_URL is set, e.g.  BASE_URL=http://localhost:8080 pytest tests/integration
"""
import json
import os
import urllib.error
import urllib.request

import pytest

BASE_URL = os.environ.get("BASE_URL", "").rstrip("/")
pytestmark = pytest.mark.skipif(not BASE_URL, reason="BASE_URL not set")


def get(path):
    try:
        with urllib.request.urlopen(f"{BASE_URL}{path}", timeout=10) as res:
            return res.status, res.read().decode()
    except urllib.error.HTTPError as err:
        return err.code, err.read().decode()


def test_live_health():
    status, body = get("/health")
    assert status == 200
    assert json.loads(body)["status"] == "ok"


def test_live_home_page():
    status, body = get("/")
    assert status == 200
    assert "RecipeKeeper" in body


def test_live_scaling():
    status, body = get("/api/recipes/alfredo-sauce?servings=12")
    assert status == 200
    assert json.loads(body)["servings"] == 12


def test_live_static_css():
    status, body = get("/static/style.css")
    assert status == 200
    assert "--accent" in body


def test_live_404():
    status, _ = get("/recipes/not-a-real-recipe")
    assert status == 404
