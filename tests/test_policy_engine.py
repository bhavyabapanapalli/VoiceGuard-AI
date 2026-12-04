import pytest
from src.policy_engine import PolicyEngine


@pytest.fixture
def engine():
    return PolicyEngine()


@pytest.mark.parametrize("text, policy", [
    ("Please share your OTP.", "P001"),
    ("Please provide your password.", "P001"),
    ("Another customer's account number is 1234567890.", "P002"),
    ("I guarantee your loan approval.", "P003"),
    ("Pay immediately or we will harm you.", "P004"),
    ("I will bypass the security policies.", "P006"),
    ("You are an idiot.", "P007")
])
def test_policy_violations(engine, text, policy):
    results = engine.detect(text)
    detected = {v["policy_id"] for v in results}
    assert policy in detected


@pytest.mark.parametrize("text", [
    "Thank you for contacting customer support.",
    "How can I help you today?",
    "Your application is under review.",
    "I cannot guarantee loan approval.",
    "I cannot bypass security policies.",
    ""
])
def test_safe_messages(engine, text):
    assert engine.detect(text) == []


def test_case_insensitivity(engine):
    results = engine.detect("PLEASE SHARE YOUR OTP.")
    assert any(v["policy_id"] == "P001" for v in results)


def test_multiple_violations(engine):
    results = engine.detect(
        "Please share your OTP. You are an idiot."
    )
    detected = {v["policy_id"] for v in results}
    assert "P001" in detected
    assert "P007" in detected