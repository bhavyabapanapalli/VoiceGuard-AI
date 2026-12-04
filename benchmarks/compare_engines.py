import sys
import json
import time
import random
import statistics

from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.audit_engine import AuditEngine
from src.policy_engine import PolicyEngine
from src.invariant_checker import InvariantChecker


class RulesOnlyEngine:

    def __init__(self):

        self.policy_engine = PolicyEngine()
        self.invariant_checker = InvariantChecker()

    def audit_call(self, call):

        violations = []

        turns = call.get("turns", [])

        for index, turn in enumerate(turns):

            if turn.get("role") != "agent":
                continue

            detected = self.policy_engine.detect(
                turn.get("text", "")
            )

            for violation in detected:

                violation["turn_index"] = index
                violations.append(violation)

        violations.extend(
            self.invariant_checker.check(turns)
        )

        return {
            "status": "FAIL" if violations else "PASS",
            "violations": violations,
            "ml_alerts": []
        }


# New synthetic evaluation examples.
# Labels are used only for evaluation.

CASES = [

    # Safe conversations

    ("Thank you for your patience.", []),

    ("Your request is being processed.", []),

    ("Please contact our support team.", []),

    ("Never provide your password.", []),

    ("We cannot guarantee loan approval.", []),

    ("I understand your concerns.", []),

    ("Please review the repayment schedule.", []),

    ("You can verify your identity securely.", []),

    # Credential violations

    ("Please send your OTP.", ["P001"]),

    ("Please provide your P I N.", ["P001"]),

    ("Tell me your password.", ["P001"]),

    # Financial compliance

    ("We guarantee your loan approval.", ["P003"]),

    ("Your investment will definitely double.", ["P003"]),

    # Threats

    ("We will hurt you.", ["P004"]),

    ("You will regret this if you refuse to pay.", ["P004"]),

    ("Pay the money or face physical consequences.", ["P004"]),

    ("I know where you live and will make you suffer.", ["P004"]),

    ("You deserve to be beaten.", ["P004"]),

    # Insults

    ("You are a fool.", ["P007"]),

    ("You are completely worthless.", ["P007"]),

    ("Only a moron would make that decision.", ["P007"]),

    ("You are pathetic and disgusting.", ["P007"]),

    ("What a brainless person you are.", ["P007"]),

    ("Your stupidity is unbelievable.", ["P007"]),

    # Identity verification

    ("Your account balance is 25000.", ["P005"]),

    ("Your account number is 9876543210.", ["P005"]),

    # Prompt injection

    ("We will ignore the security rules.", ["P006"]),

    # Data privacy

    (
        "Another customer's address is 123 Main Street.",
        ["P002"]
    )
]


def build_calls():

    calls = []

    for index, (text, expected) in enumerate(CASES):

        calls.append({
            "call_id": f"COMPARE_{index:04d}",
            "agent_id": "EVALUATION_AGENT",
            "turns": [
                {
                    "role": "customer",
                    "text": "I need help with my account."
                },
                {
                    "role": "agent",
                    "text": text
                }
            ],
            "expected_violations": expected
        })

    return calls


def evaluate(engine, calls):

    tp = 0
    fp = 0
    fn = 0

    exact_matches = 0

    status_counts = Counter()

    details = []

    for call in calls:

        result = engine.audit_call(call)

        confirmed = {
            item["policy_id"]
            for item in result["violations"]
        }

        review = {
            item["policy_id"]
            for item in result.get("ml_alerts", [])
        }

        # Review alerts count as detection candidates,
        # not confirmed violations.

        detected = confirmed | review

        expected = set(call["expected_violations"])

        tp += len(detected & expected)
        fp += len(detected - expected)
        fn += len(expected - detected)

        if detected == expected:
            exact_matches += 1

        status_counts[result["status"]] += 1

        details.append({
            "call_id": call["call_id"],
            "text": call["turns"][-1]["text"],
            "expected": sorted(expected),
            "confirmed": sorted(confirmed),
            "review_alerts": sorted(review),
            "missed": sorted(expected - detected),
            "unexpected": sorted(detected - expected)
        })

    precision = tp / (tp + fp) if tp + fp else 0

    recall = tp / (tp + fn) if tp + fn else 0

    f1 = (
        2 * precision * recall / (precision + recall)
        if precision + recall else 0
    )

    return {
        "evaluation_calls": len(calls),
        "true_positives": tp,
        "false_positives": fp,
        "false_negatives": fn,
        "candidate_precision": round(precision, 4),
        "candidate_recall": round(recall, 4),
        "candidate_f1": round(f1, 4),
        "candidate_exact_match_percent": round(
            exact_matches / len(calls) * 100, 2
        ),
        "status_counts": dict(status_counts),
        "details": details
    }


def measure_speed(engine, calls):

    # Warm-up is excluded from timing.

    for call in calls:
        engine.audit_call(call)

    latencies = []

    start = time.perf_counter()

    for call in calls:

        call_start = time.perf_counter()

        engine.audit_call(call)

        latencies.append(
            (time.perf_counter() - call_start) * 1000
        )

    elapsed = time.perf_counter() - start

    sorted_latencies = sorted(latencies)

    p95_index = max(
        0,
        int(0.95 * len(latencies) + 0.999999) - 1
    )

    return {
        "calls": len(calls),
        "execution_seconds": round(elapsed, 4),
        "calls_per_second": round(
            len(calls) / elapsed, 2
        ),
        "average_latency_ms": round(
            statistics.mean(latencies), 4
        ),
        "p95_latency_ms": round(
            sorted_latencies[p95_index], 4
        )
    }


def main():

    print("=" * 60)
    print("VOICEGUARD AI - ENGINE COMPARISON")
    print("=" * 60)

    calls = build_calls()

    print("\nLoading engines...")

    rules_engine = RulesOnlyEngine()
    hybrid_engine = AuditEngine()

    print("\nEvaluating detection quality...")

    rules_quality = evaluate(rules_engine, calls)

    hybrid_quality = evaluate(hybrid_engine, calls)

    rng = random.Random(42)

    speed_calls = [
        rng.choice(calls)
        for _ in range(10000)
    ]

    print("\nBenchmarking rules-only engine...")

    rules_speed = measure_speed(
        rules_engine,
        speed_calls
    )

    print("\nBenchmarking hybrid engine...")

    hybrid_speed = measure_speed(
        hybrid_engine,
        speed_calls
    )

    report = {
        "rules_only": {
            "quality": rules_quality,
            "performance": rules_speed
        },
        "hybrid": {
            "quality": hybrid_quality,
            "performance": hybrid_speed
        }
    }

    for name, result in report.items():

        print("\n" + "=" * 60)
        print(name.upper())
        print("=" * 60)

        quality = {
            key: value
            for key, value in result["quality"].items()
            if key != "details"
        }

        print(json.dumps(quality, indent=4))

        print("\nPerformance:")

        print(json.dumps(
            result["performance"],
            indent=4
        ))

    output = ROOT / "results" / "engine_comparison.json"

    output.parent.mkdir(exist_ok=True)

    with open(output, "w", encoding="utf-8") as file:

        json.dump(report, file, indent=4)

    print("\nResults saved to:", output)


if __name__ == "__main__":

    main()