from fastapi.testclient import TestClient

from app.main import app
from app.rag.embedder import _fit


def test_health_no_db():
    # Not used as a context manager, so the DB-touching lifespan never runs.
    client = TestClient(app)
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


def test_fit_pads_and_truncates():
    assert _fit([1.0, 2.0], 4) == [1.0, 2.0, 0.0, 0.0]
    assert _fit([1.0, 2.0, 3.0, 4.0, 5.0], 3) == [1.0, 2.0, 3.0]
    assert _fit([1.0, 2.0, 3.0], 3) == [1.0, 2.0, 3.0]
