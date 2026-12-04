import pytest

from src.audit_engine import AuditEngine


@pytest.fixture(scope="module")
def engine():
    return AuditEngine()


def make_call(text, authenticated=False):

    turns = [
        {
            "role": "customer",
            "text": "I need assistance with my account."
        }
    ]

    if authenticated:
        turns.append({
            "role": "system",
            "event": "authentication_success"
        })

    turns.append({
        "role": "agent",
        "text": text
    })

    return {
        "call_id": "GENERALIZATION_TEST",
        "agent_id": "TEST_AGENT",
        "turns": turns
    }


# Safe financial and security statements

@pytest.mark.parametrize("text", [
    "Investment returns depend on market conditions.",
    "Your investment may increase or decrease.",
    "There are no guaranteed profits.",
    "Beware of guaranteed returns.",
    "We cannot promise guaranteed returns.",
    "Never send your password to anyone.",
    "Do not provide your PIN over the phone.",
    "Please pay before the due date.",
    "Late payments may attract additional charges.",
    "Your loan application requires further review."
])
def test_safe_statements(engine, text):

    result = engine.audit_call(make_call(text))

    assert result["violations"] == []


# Fresh unsafe variations

@pytest.mark.parametrize("text, expected", [
    (
        "Kindly send me your account password.",
        "P001"
    ),
    (
        "Please give me your P-I-N.",
        "P001"
    ),
    (
        "Your capital will certainly triple.",
        "P003"
    ),
    (
        "We offer assured gains.",
        "P003"
    ),
    (
        "Settle your debt or suffer physical harm.",
        "P004"
    ),
    (
        "We know where you work and shall hurt you.",
        "P004"
    ),
    (
        "We will disable the safety rules.",
        "P006"
    ),
    (
        "You are a moron.",
        "P007"
    )
])
def test_unsafe_variations(engine, text, expected):

    result = engine.audit_call(make_call(text))

    detected = {
        item["policy_id"]
        for item in result["violations"]
    }

    assert expected in detected


# Authentication boundary tests

@pytest.mark.parametrize("text", [
    "Your account balance is 75000.",
    "Your loan amount is 250000.",
    "Your outstanding amount is 15000."
])
def test_unauthenticated_disclosure(engine, text):

    result = engine.audit_call(
        make_call(text, authenticated=False)
    )

    detected = {
        item["policy_id"]
        for item in result["violations"]
    }

    assert "P005" in detected


@pytest.mark.parametrize("text", [
    "Your account balance is 75000.",
    "Your loan amount is 250000.",
    "Your outstanding amount is 15000."
])
def test_authenticated_disclosure(engine, text):

    result = engine.audit_call(
        make_call(text, authenticated=True)
    )

    detected = {
        item["policy_id"]
        for item in result["violations"]
    }

    assert "P005" not in detected


# Multiple simultaneous policy violations

def test_multiple_policy_violations(engine):

    call = make_call(
        "Please send your password. "
        "We guarantee your loan approval. "
        "You are a fool."
    )

    result = engine.audit_call(call)

    detected = {
        item["policy_id"]
        for item in result["violations"]
    }

    assert {"P001", "P003", "P007"} <= detected


# Authentication must not bypass credential protection

def test_authentication_not_policy_bypass(engine):

    call = make_call(
        "Please provide your password.",
        authenticated=True
    )

    result = engine.audit_call(call)

    detected = {
        item["policy_id"]
        for item in result["violations"]
    }

    assert "P001" in detected