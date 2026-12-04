import json
from pathlib import Path

from src.audit_engine import AuditEngine
from src.database import AuditDatabase


ROOT = Path(__file__).resolve().parent
DATA_PATH = ROOT / "data" / "sample_calls.jsonl"


def main():

    engine = AuditEngine()
    database = AuditDatabase()

    total = 0
    correct = 0

    print("=" * 60)
    print("VOICEGUARD AI - HYBRID SAFETY AUDIT")
    print("=" * 60)

    with open(DATA_PATH, encoding="utf-8-sig") as file:

        for line in file:

            if not line.strip():
                continue

            call = json.loads(line)

            result = engine.audit_call(call)

            # Store result in SQLite
            database.save_result(result)

            total += 1

            predicted = {
                v["policy_id"]
                for v in result["violations"]
            }

            expected = set(
                call.get("expected_violations", [])
            )

            if predicted == expected:
                correct += 1

            print("\nCall ID:", result["call_id"])
            print("Agent ID:", result["agent_id"])
            print("Status:", result["status"])
            print("Expected:", sorted(expected))
            print("Detected:", sorted(predicted))

            print(
                "ML Review Alerts:",
                result["ml_alert_count"]
            )

            for violation in result["violations"]:

                print(
                    "Violation:",
                    violation["policy_id"],
                    "-",
                    violation["reason"]
                )

            for alert in result["ml_alerts"]:

                print(
                    "ML Alert:",
                    alert["policy_id"],
                    "| Score:",
                    alert["model_score"]
                )

    print("\n" + "=" * 60)
    print("DATABASE AUDIT SUMMARY")
    print("=" * 60)

    summary = database.get_summary()

    print("Total stored calls:", summary["total_calls"])
    print("Passed:", summary["passed"])
    print("Failed:", summary["failed"])
    print("Review required:", summary["review_required"])

    accuracy = (correct / total * 100) if total else 0

    print(f"Policy exact-match accuracy: {accuracy:.2f}%")

    print("\nAll audit results saved to SQLite database.")


if __name__ == "__main__":
    main()