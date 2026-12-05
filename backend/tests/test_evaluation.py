"""Small deterministic regression set; not a general accuracy benchmark."""

import pytest

from app.main import check_claim


@pytest.mark.parametrize(
    ("claim", "evidence", "expected"),
    [
        ("The project uses Python for its backend.", "The project uses Python for its backend.", "supported"),
        ("The service is not available today.", "The service is available today.", "contradicted"),
        ("The service costs $100 per month.", "The service costs $10 per month.", "contradicted"),
        ("Saturn has a large ring system.", "The capital of France is Paris.", "unverified"),
        ("The service costs $100 per month.", "The service has a monthly cost.", "unverified"),
    ],
)
def test_regression_examples(claim, evidence, expected):
    assert check_claim(claim, evidence).status == expected
