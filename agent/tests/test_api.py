import os

os.environ.setdefault("NIGHTWATCH_CONSUMER", "false")
os.environ.setdefault("NIGHTWATCH_LLM_ENABLED", "false")

from conftest import falco_miner_payload  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from nightwatch.main import app  # noqa: E402


def test_health_and_ingest_and_list():
    with TestClient(app) as client:
        assert client.get("/healthz").json()["status"] == "ok"
        assert client.get("/readyz").status_code == 200
        resp = client.post("/api/ingest/falco", json=falco_miner_payload())
        assert resp.status_code == 200
        [incident_id] = resp.json()["incidents"]
        listed = client.get("/api/incidents").json()
        assert listed[0]["id"] == incident_id
        assert listed[0]["triage"]["decided_by"] == "rules"
        assert client.get("/api/usage").json()["alert"] == 1
        assert "nightwatch_alerts_total" in client.get("/metrics").text


def test_unknown_source_is_rejected():
    with TestClient(app) as client:
        assert client.post("/api/ingest/carrier-pigeon", json={}).status_code == 422
