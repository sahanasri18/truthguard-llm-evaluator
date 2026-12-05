from fastapi.testclient import TestClient
from app.main import app, check_claim, split_claims

client = TestClient(app)

def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"

def test_split_claims():
    assert split_claims("The sky is blue. Water is wet.") == ["The sky is blue.", "Water is wet."]

def test_matching_evidence_is_supported():
    result = check_claim("The project uses Python for its backend.", "The project uses Python for its backend.")
    assert result.status == "supported"

def test_opposite_negation_is_contradicted():
    result = check_claim("The service is not available today.", "The service is available today.")
    assert result.status == "contradicted"

def test_missing_evidence_is_unverified():
    result = check_claim("Saturn has a large ring system.", "The capital of France is Paris.")
    assert result.status == "unverified"

def test_verify_endpoint():
    response = client.post("/api/verify", json={"answer": "The service is available today.", "evidence": "The service is available today."})
    assert response.status_code == 200
    assert response.json()["supported"] == 1

def test_short_inputs_rejected():
    response = client.post("/api/verify", json={"answer": "tiny", "evidence": "also tiny"})
    assert response.status_code == 422
