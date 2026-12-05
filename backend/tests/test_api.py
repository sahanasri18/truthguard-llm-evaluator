from fastapi.testclient import TestClient

from app import main
from app.main import app, check_claim
from app.extractor import split_claims_rule_based, _is_exact_excerpt

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_rule_based_split_claims():
    assert split_claims_rule_based("The sky is blue. Water is wet.") == ["The sky is blue.", "Water is wet."]


def test_matching_evidence_is_supported():
    result = check_claim("The project uses Python for its backend.", "The project uses Python for its backend.")
    assert result.status == "supported"


def test_opposite_negation_is_contradicted():
    result = check_claim("The service is not available today.", "The service is available today.")
    assert result.status == "contradicted"


def test_missing_evidence_is_unverified():
    result = check_claim("Saturn has a large ring system.", "The capital of France is Paris.")
    assert result.status == "unverified"


def test_verify_endpoint_uses_rule_fallback(monkeypatch):
    monkeypatch.setattr(main, "extract_claims_with_gemini", lambda _: None)
    response = client.post("/api/verify", json={
        "answer": "The service is available today.",
        "evidence": "The service is available today."
    })
    assert response.status_code == 200
    body = response.json()
    assert body["supported"] == 1
    assert body["extraction_method"] == "rule_based_fallback"


def test_verify_endpoint_accepts_ai_claim_excerpts(monkeypatch):
    monkeypatch.setattr(main, "extract_claims_with_gemini", lambda _: ["The service is available today."])
    response = client.post("/api/verify", json={
        "answer": "The service is available today. This is a second sentence.",
        "evidence": "The service is available today."
    })
    assert response.status_code == 200
    assert response.json()["extraction_method"] == "gemini"


def test_short_inputs_rejected():
    response = client.post("/api/verify", json={"answer": "tiny", "evidence": "also tiny"})
    assert response.status_code == 422


def test_extractor_requires_verbatim_claims():
    assert _is_exact_excerpt("The earth orbits the Sun.", "Fact: The earth orbits the Sun.")
    assert not _is_exact_excerpt("The earth is the third planet.", "The earth orbits the Sun.")


def test_rule_based_fallback_keeps_nonempty_answer():
    assert split_claims_rule_based("A short note.") == ["A short note."]


def test_numeric_conflict_is_not_marked_supported():
    result = check_claim("The service costs $100 per month.", "The service costs $10 per month.")
    assert result.status == "contradicted"


def test_claim_number_without_evidence_number_is_unverified():
    result = check_claim("The service costs $100 per month.", "The service has a monthly cost.")
    assert result.status == "unverified"


def test_ai_evidence_review_is_used_when_valid(monkeypatch):
    monkeypatch.setattr(main, "extract_claims_with_gemini", lambda _: ["The service is available today."])
    monkeypatch.setattr(main, "verify_with_gemini", lambda claims, evidence: [{
        "claim": claims[0],
        "status": "supported",
        "explanation": "The supplied passage directly states this.",
        "matched_evidence": "The service is available today."
    }])
    response = client.post("/api/verify", json={
        "answer": "The service is available today.",
        "evidence": "The service is available today."
    })
    assert response.status_code == 200
    body = response.json()
    assert body["verification_method"] == "gemini_evidence_review"
    assert body["claims"][0]["matched_evidence"] == "The service is available today."


def test_opposite_meaning_terms_are_contradicted():
    result = check_claim("The Earth is flat.", "The Earth is round.")
    assert result.status == "contradicted"
