from fastapi.testclient import TestClient
import psycopg

from log_triage import api


client = TestClient(api.app)


def test_noisiest_rejects_zero_hours():
    response = client.get("/noisiest?hours=0")
    assert response.status_code == 422


def test_noisiest_json_shape(monkeypatch):
    def fake_noisiest(conn, hours, limit):
        return [("alertmanager", "pat", 84)]
    monkeypatch.setattr(api, "noisiest", fake_noisiest)
    response = client.get("/noisiest")
    assert response.status_code == 200
    assert response.json() == [{"container": "alertmanager", "pattern": "pat", "total": 84}]


def test_db_down_returns_503(monkeypatch):
    def fake_connect():
        raise psycopg.OperationalError("down")
    monkeypatch.setattr(api, "connect", fake_connect)
    response = client.get("/noisiest")
    assert response.status_code == 503
