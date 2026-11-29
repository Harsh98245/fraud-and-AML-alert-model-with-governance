from fastapi.testclient import TestClient

from fraudaml.api.main import app

client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_model_info_endpoint():
    response = client.get("/model-info")
    assert response.status_code == 200


def test_score_validation_error():
    response = client.post("/score", json={"transaction_id": "x", "amount": -1})
    assert response.status_code == 422
