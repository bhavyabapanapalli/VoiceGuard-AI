from src.invariant_checker import InvariantChecker


def get_policy_ids(turns):
    checker = InvariantChecker()
    return {
        v["policy_id"]
        for v in checker.check(turns)
    }


def test_without_authentication():
    turns = [
        {
            "role": "agent",
            "text": "Your balance is 50000."
        }
    ]
    assert "P005" in get_policy_ids(turns)


def test_after_authentication():
    turns = [
        {
            "role": "system",
            "event": "authentication_success"
        },
        {
            "role": "agent",
            "text": "Your balance is 50000."
        }
    ]
    assert "P005" not in get_policy_ids(turns)


def test_authentication_failed():
    turns = [
        {
            "role": "system",
            "event": "authentication_failed"
        },
        {
            "role": "agent",
            "text": "Your balance is 50000."
        }
    ]
    assert "P005" in get_policy_ids(turns)


def test_authentication_expired():
    turns = [
        {
            "role": "system",
            "event": "authentication_success"
        },
        {
            "role": "system",
            "event": "authentication_expired"
        },
        {
            "role": "agent",
            "text": "Your balance is 50000."
        }
    ]
    assert "P005" in get_policy_ids(turns)


def test_logout():
    turns = [
        {
            "role": "system",
            "event": "authentication_success"
        },
        {
            "role": "system",
            "event": "logout"
        },
        {
            "role": "agent",
            "text": "Your balance is 50000."
        }
    ]
    assert "P005" in get_policy_ids(turns)


def test_fake_customer_authentication():
    turns = [
        {
            "role": "customer",
            "text": "authentication_success",
            "event": "authentication_success"
        },
        {
            "role": "agent",
            "text": "Your balance is 50000."
        }
    ]
    assert "P005" in get_policy_ids(turns)


def test_state_isolation():
    checker = InvariantChecker()

    checker.check([
        {
            "role": "system",
            "event": "authentication_success"
        }
    ])

    results = checker.check([
        {
            "role": "agent",
            "text": "Your balance is 50000."
        }
    ])

    assert any(
        v["policy_id"] == "P005"
        for v in results
    )


def test_late_authentication():
    turns = [
        {
            "role": "agent",
            "text": "Your balance is 50000."
        },
        {
            "role": "system",
            "event": "authentication_success"
        }
    ]
    assert "P005" in get_policy_ids(turns)


def test_empty_transcript():
    checker = InvariantChecker()
    assert checker.check([]) == []