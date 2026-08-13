"""The orchestrator serves the shared repo-URL UI at GET /."""
from __future__ import annotations

from fastapi.testclient import TestClient

from agent.main import build_app


def test_ui_served_at_root():
    client = TestClient(build_app())
    response = client.get("/")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert "Orchestrator" in response.text
    assert "/run" in response.text  # the UI posts to the same endpoint the API uses
