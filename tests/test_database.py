from concurrent.futures import ThreadPoolExecutor
import sqlite3
import pytest

from src.database import AuditDatabase


@pytest.fixture
def database(tmp_path):
    path = tmp_path / "test_audit.db"
    return AuditDatabase(path), path


def make_result(index, status="PASS"):
    return {
        "call_id": f"CALL_{index}",
        "agent_id": "AGENT_001",
        "status": status,
        "violation_count": 0,
        "ml_alert_count": 0,
        "violations": [],
        "ml_alerts": []
    }


def count_records(path):
    with sqlite3.connect(path) as conn:
        return conn.execute(
            "SELECT COUNT(*) FROM audit_results"
        ).fetchone()[0]


def test_database_insert(database):
    db, path = database
    db.save_result(make_result(1))
    assert count_records(path) == 1


def test_duplicate_call_id(database):
    db, path = database
    db.save_result(make_result(1))
    db.save_result(make_result(1))
    assert count_records(path) == 1


def test_data_persistence(database):
    db, path = database
    db.save_result(make_result(1))
    reopened = AuditDatabase(path)
    assert count_records(path) == 1


def test_concurrent_writes(database):
    db, path = database

    with ThreadPoolExecutor(max_workers=8) as executor:
        list(executor.map(
            db.save_result,
            [make_result(i) for i in range(100)]
        ))

    assert count_records(path) == 100


def test_concurrent_duplicate_writes(database):
    db, path = database

    with ThreadPoolExecutor(max_workers=8) as executor:
        list(executor.map(
            db.save_result,
            [make_result(1) for _ in range(50)]
        ))

    assert count_records(path) == 1
