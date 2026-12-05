from __future__ import annotations

import re
from typing import Literal

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, field_validator

from app.extractor import extract_claims_with_gemini, split_claims_rule_based
from app.verifier import verify_with_gemini

app = FastAPI(
    title="TruthGuard API",
    description="Evidence-grounded checking of AI-generated answers.",
    version="0.3.0",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

Status = Literal["supported", "contradicted", "unverified"]


class VerifyRequest(BaseModel):
    answer: str = Field(min_length=10, max_length=12000)
    evidence: str = Field(min_length=10, max_length=20000)

    @field_validator("answer", "evidence")
    @classmethod
    def strip_and_require_text(cls, value: str) -> str:
        cleaned = value.strip()
        if len(cleaned) < 10:
            raise ValueError("Please provide at least 10 non-space characters.")
        return cleaned


class ClaimResult(BaseModel):
    claim: str
    status: Status
    explanation: str
    matched_evidence: str | None = None


class VerifyResponse(BaseModel):
    total_claims: int
    supported: int
    contradicted: int
    unverified: int
    scope_note: str
    extraction_method: Literal["gemini", "rule_based_fallback"]
    verification_method: Literal["gemini_evidence_review", "rule_based_baseline"]
    claims: list[ClaimResult]


def terms(text: str) -> set[str]:
    return {
        token.lower()
        for token in re.findall(r"[A-Za-z0-9]+", text)
        if len(token) > 2
    }


def overlap_score(claim: str, sentence: str) -> float:
    claim_terms = terms(claim)
    evidence_terms = terms(sentence)
    if not claim_terms or not evidence_terms:
        return 0.0
    return len(claim_terms & evidence_terms) / len(claim_terms)


OPPOSITE_TERMS = (
    ("increase", "decrease"), ("increased", "decreased"),
    ("rise", "fall"), ("rises", "falls"),
    ("higher", "lower"), ("greater", "less"),
    ("more", "less"), ("true", "false"),
    ("correct", "incorrect"), ("positive", "negative"),
    ("safe", "unsafe"), ("enabled", "disabled"),
    ("open", "closed"), ("available", "unavailable"),
    ("present", "absent"), ("pass", "fail"),
    ("passed", "failed"), ("before", "after"),
    ("above", "below"), ("accept", "reject"),
    ("approve", "deny"), ("flat", "round"),
    ("legal", "illegal"),
)


def has_opposite_term(claim: str, evidence: str) -> bool:
    claim_terms = terms(claim)
    evidence_terms = terms(evidence)
    return any(
        (left in claim_terms and right in evidence_terms)
        or (right in claim_terms and left in evidence_terms)
        for left, right in OPPOSITE_TERMS
    )


def check_claim(claim: str, evidence: str) -> ClaimResult:
    """Conservative lexical baseline used when the optional AI reviewer is unavailable."""
    passages = [
        item.strip()
        for item in re.split(r"(?<=[.!?])\s+|\n+", evidence)
        if item.strip()
    ]
    ranked = sorted(
        ((overlap_score(claim, item), item) for item in passages),
        key=lambda pair: pair[0],
        reverse=True,
    )
    if not ranked or ranked[0][0] < 0.45:
        return ClaimResult(
            claim=claim,
            status="unverified",
            explanation="No sufficiently similar evidence sentence was found. This is not proof that the claim is false.",
        )

    score, match = ranked[0]
    if score >= 0.45 and has_opposite_term(claim, match):
        return ClaimResult(
            claim=claim,
            status="contradicted",
            explanation="The closest evidence contains a word with an opposite meaning to a key term in the claim.",
            matched_evidence=match,
        )
    number_pattern = r"\b\d+(?:[.,]\d+)?%?\b"
    claim_numbers = set(re.findall(number_pattern, claim))
    evidence_numbers = set(re.findall(number_pattern, match))
    non_numeric_overlap = overlap_score(
        re.sub(number_pattern, "", claim),
        re.sub(number_pattern, "", match),
    )
    if claim_numbers and not evidence_numbers:
        return ClaimResult(
            claim=claim,
            status="unverified",
            explanation="The claim contains a number, but the matched evidence does not. Numeric details cannot be checked from this passage.",
            matched_evidence=match,
        )
    if (
        claim_numbers
        and evidence_numbers
        and not claim_numbers.issubset(evidence_numbers)
        and non_numeric_overlap >= 0.5
    ):
        return ClaimResult(
            claim=claim,
            status="contradicted",
            explanation="The closest evidence contains a different numeric value from the claim.",
            matched_evidence=match,
        )

    negation = r"\b(not|never|no|cannot|can't|doesn't|isn't|aren't)\b"
    claim_negated = bool(re.search(negation, claim, re.I))
    evidence_negated = bool(re.search(negation, match, re.I))
    if score >= 0.6 and claim_negated != evidence_negated:
        return ClaimResult(
            claim=claim,
            status="contradicted",
            explanation="The closest evidence has strong term overlap but expresses an opposite negation.",
            matched_evidence=match,
        )
    if score >= 0.6:
        return ClaimResult(
            claim=claim,
            status="supported",
            explanation="The closest evidence shares key terms with this claim. Review wording and context before relying on it.",
            matched_evidence=match,
        )
    return ClaimResult(
        claim=claim,
        status="unverified",
        explanation="Some terms overlap, but the match is too weak for a reliable decision.",
        matched_evidence=match,
    )


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "truthguard-api"}


@app.post("/api/verify", response_model=VerifyResponse)
def verify(request: VerifyRequest) -> VerifyResponse:
    extracted = extract_claims_with_gemini(request.answer)
    if extracted:
        claims = extracted
        extraction_method = "gemini"
    else:
        claims = split_claims_rule_based(request.answer)
        extraction_method = "rule_based_fallback"

    ai_results = verify_with_gemini(claims, request.evidence)
    if ai_results:
        results = [ClaimResult(**item) for item in ai_results]
        verification_method = "gemini_evidence_review"
    else:
        results = [check_claim(claim, request.evidence) for claim in claims]
        verification_method = "rule_based_baseline"

    counts = {
        status: sum(item.status == status for item in results)
        for status in ("supported", "contradicted", "unverified")
    }
    return VerifyResponse(
        total_claims=len(results),
        supported=counts["supported"],
        contradicted=counts["contradicted"],
        unverified=counts["unverified"],
        scope_note=(
            "Results apply only to the reference text you supplied. "
            "A model review or lexical match is not proof of universal truth."
        ),
        extraction_method=extraction_method,
        verification_method=verification_method,
        claims=results,
    )
