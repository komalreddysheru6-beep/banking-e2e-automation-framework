import pytest

from ai_assistant.test_generator import AITestGenerator
from ai_assistant.failure_analyzer import FailureAnalyzer

pytestmark = [pytest.mark.ai, pytest.mark.regression]


def test_openapi_endpoint_discovery():
    generator = AITestGenerator()

    specification = generator.fetch_openapi()
    endpoints = generator.extract_endpoints(specification)

    assert len(endpoints) >= 13

    assert any(
        endpoint["path"] == "/api/transactions/transfer"
        and endpoint["method"] == "POST"
        for endpoint in endpoints
    )


def test_test_generation_prompt():
    generator = AITestGenerator()

    prompt = generator.generate_prompt({
        "path": "/api/transactions/transfer",
        "method": "POST"
    })

    assert "boundary" in prompt
    assert "security" in prompt
    assert "/api/transactions/transfer" in prompt
    assert "paise" in prompt


@pytest.mark.parametrize(
    "error, expected",
    [
        ("Timeout waiting for response", "ENVIRONMENT_OR_TIMEOUT"),
        ("Locator strict mode violation", "LOCATOR_FAILURE"),
        ("SQLite database error", "DATABASE_FAILURE"),
        ("401 Unauthorized", "AUTHENTICATION_OR_AUTHORIZATION"),
        ("AssertionError: expected 200", "ASSERTION_FAILURE"),
        ("Unexpected issue", "UNKNOWN_FAILURE")
    ]
)
def test_failure_classification(error, expected):
    analyzer = FailureAnalyzer()

    assert analyzer.classify(error) == expected


def test_sensitive_data_redaction():
    analyzer = FailureAnalyzer()

    result = analyzer.sanitize(
        "Bearer abc123xyz customer@example.com"
    )

    assert "abc123xyz" not in result
    assert "customer@example.com" not in result
    assert "[REDACTED]" in result


def test_failure_analysis_prompt():
    analyzer = FailureAnalyzer()

    analysis = analyzer.analyze(
        "test_transfer",
        "AssertionError: expected balance 700000"
    )

    prompt = analyzer.generate_prompt(analysis)

    assert analysis["category"] == "ASSERTION_FAILURE"
    assert analysis["requires_review"] is True
    assert "test_transfer" in prompt
    assert "root cause" in prompt
