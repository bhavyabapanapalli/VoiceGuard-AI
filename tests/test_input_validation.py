import pytest
from src.continuous_auditor import validate_call


def make_call(turns):
    return {
        "call_id": "TEST_001",
        "agent_id": "AGENT_001",
        "turns": turns
    }


@pytest.mark.parametrize("call", [
    None,
    [],
    {},
    {"call_id": "", "agent_id": "A001", "turns": []},
    {"call_id": "C001", "agent_id": "", "turns": []},
    make_call([]),
    make_call([None]),
    make_call([{"role": "unknown", "text": "Hello"}]),
    make_call([{"role": "agent", "text": ""}]),
    make_call([{"role": "agent", "text": 123}]),
    make_call([{"role": "customer", "text": "Hello"}]),
    make_call([{"role": "system", "event": "invalid_event"}]),
    make_call([
        {"role": "customer", "text": "Verified",
         "event": "authentication_success"},
        {"role": "agent", "text": "Your balance is 50000."}
    ])
])
def test_invalid_calls(call):
    with pytest.raises(ValueError):
        validate_call(call)


def test_valid_call():
    call = make_call([
        {"role": "agent", "text": "How can I help you?"}
    ])
    assert validate_call(call) == call


def test_valid_authenticated_call():
    call = make_call([
        {"role": "system", "event": "authentication_success"},
        {"role": "agent", "text": "Your balance is 50000."}
    ])
    assert validate_call(call) == call
