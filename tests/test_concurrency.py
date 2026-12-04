from concurrent.futures import ThreadPoolExecutor

import pytest
from src.audit_engine import AuditEngine


@pytest.fixture(scope="module")
def engine():
    return AuditEngine()


def make_call(index):
    authenticated = index % 2 == 0

    turns = [
        {"role": "customer", "text": "Check my balance."}
    ]

    if authenticated:
        turns.append({
            "role": "system",
            "event": "authentication_success"
        })

    turns.append({
        "role": "agent",
        "text": "Your account balance is 50000."
    })

    return {
        "call_id": f"CONCURRENT_{index}",
        "agent_id": f"AGENT_{index % 10}",
        "turns": turns
    }


@pytest.mark.parametrize("workers", [2, 4, 8, 16])
def test_concurrent_state_isolation(engine, workers):

    calls = [make_call(i) for i in range(100)]

    with ThreadPoolExecutor(max_workers=workers) as executor:
        results = list(executor.map(engine.audit_call, calls))

    assert len(results) == 100

    for index, result in enumerate(results):

        detected = {
            v["policy_id"]
            for v in result["violations"]
        }

        assert result["call_id"] == f"CONCURRENT_{index}"

        if index % 2 == 0:
            assert "P005" not in detected
        else:
            assert "P005" in detected


def test_parallel_sequential_consistency(engine):

    calls = [make_call(i) for i in range(100)]

    sequential = [
        engine.audit_call(call)
        for call in calls
    ]

    with ThreadPoolExecutor(max_workers=8) as executor:
        parallel = list(executor.map(engine.audit_call, calls))

    assert sequential == parallel


def test_concurrent_unique_call_ids(engine):

    calls = [make_call(i) for i in range(100)]

    with ThreadPoolExecutor(max_workers=8) as executor:
        results = list(executor.map(engine.audit_call, calls))

    ids = [result["call_id"] for result in results]

    assert len(ids) == 100
    assert len(set(ids)) == 100
