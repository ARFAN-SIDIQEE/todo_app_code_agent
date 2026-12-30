import os
from fastapi.testclient import TestClient
import app

def test_read_root_html(tmp_path, monkeypatch):
    client = TestClient(app.app)
    response = client.get("/")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert "Todo App" in response.text
