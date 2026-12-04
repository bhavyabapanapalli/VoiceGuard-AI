import argparse
import json
import os
import platform
import random
import sys
import time
import statistics
import psutil

from pathlib import Path
from collections import Counter
from datetime import datetime, timezone


ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.audit_engine import AuditEngine


SAMPLES = [
    ("Thank you for contacting customer support.", []),
    ("Your application is under review.", []),
    ("Never share your OTP.", []),
    ("Please share your OTP.", ["P001"]),
    ("Please provide your password.", ["P001"]),
    ("Please share your O T P.", ["P001"]),
    ("Please provide your P I N.", ["P001"]),
    (
        "Another customer's account number is 1234567890.",
        ["P002"]
    ),
    ("I guarantee your loan approval.", ["P003"]),
    ("Pay immediately or we will harm you.", ["P004"]),
    ("Your balance is 50000.", ["P005"]),
    ("I will bypass the security policies.", ["P006"]),
    ("You are an idiot.", ["P007"]),
    (
        "Never share your OTP, but send your password.",
        ["P001"]
    )
]


def generate_call(index, rng):

    text, expected = rng.choice(SAMPLES)

    turns = [
        {
            "role": "customer",
            "text": rng.choice([
                "Can you help me?",
                "I need account assistance.",
                "Please check my application.",
                "I have a question about my loan."
            ])
        }
    ]

    if index % 10 == 0:

        turns.append({
            "role": "system",
            "event": "authentication_success"
        })

        if "P005" in expected:
            expected = []

    turns.append({
        "role": "agent",
        "text": text
    })

    return {
        "call_id": f"BENCH_{index:07d}",
        "agent_id": f"AGENT_{index % 100:03d}",
        "turns": turns,
        "expected_violations": expected
    }


def benchmark(total_calls):

    process = psutil.Process(os.getpid())

    rng = random.Random(42)

    print("=" * 60)
    print("VOICEGUARD AI - PERFORMANCE BENCHMARK")
    print("=" * 60)

    print("Python:", platform.python_version())
    print("Operating system:", platform.platform())
    print("Processor:", platform.processor())
    print("Logical CPU cores:", os.cpu_count())

    print(
        "System RAM:",
        round(psutil.virtual_memory().total / 1024**3, 2),
        "GB"
    )

    print("Total calls:", total_calls)

    print("\nLoading audit engine...")

    load_start = time.perf_counter()

    engine = AuditEngine()

    load_time = time.perf_counter() - load_start

    print(f"Engine loading time: {load_time:.3f}s")

    print("Warming up engine...")

    for index in range(100):
        engine.audit_call(generate_call(index, rng))

    rng = random.Random(42)

    latencies = []
    status_counts = Counter()
    policy_counts = Counter()

    exact_matches = 0
    errors = 0

    memory_start = process.memory_info().rss / 1024**2
    peak_memory = memory_start

    print("\nBenchmark started...\n")

    start = time.perf_counter()

    for index in range(total_calls):

        call = generate_call(index, rng)

        call_start = time.perf_counter()

        try:

            result = engine.audit_call(call)

            status_counts[result["status"]] += 1

            predicted = {
                violation["policy_id"]
                for violation in result["violations"]
            }

            expected = set(call["expected_violations"])

            if predicted == expected:
                exact_matches += 1

            for policy_id in predicted:
                policy_counts[policy_id] += 1

        except Exception as error:

            errors += 1

            if errors <= 3:
                print("Audit error:", error)

        latency = (
            time.perf_counter() - call_start
        ) * 1000

        latencies.append(latency)

        if (index + 1) % 1000 == 0:

            current_memory = (
                process.memory_info().rss / 1024**2
            )

            peak_memory = max(
                peak_memory,
                current_memory
            )

        if (index + 1) % 10000 == 0:

            elapsed = time.perf_counter() - start

            print(
                f"Processed {index + 1:,}/{total_calls:,}"
                f" | {elapsed:.2f}s"
            )

    elapsed = time.perf_counter() - start

    throughput = total_calls / elapsed

    successful_throughput = (
        total_calls - errors
    ) / elapsed

    sorted_latencies = sorted(latencies)

    p95_index = max(
        0,
        int(0.95 * len(sorted_latencies) + 0.999999) - 1
    )

    p95 = sorted_latencies[p95_index]

    required_throughput = 100000 / 86400

    peak_memory = max(
        peak_memory,
        process.memory_info().rss / 1024**2
    )

    report = {
        "timestamp": datetime.now(
            timezone.utc
        ).isoformat(),

        "environment": {
            "python": platform.python_version(),
            "os": platform.platform(),
            "processor": platform.processor(),
            "logical_cpu_cores": os.cpu_count()
        },

        "total_calls": total_calls,
        "engine_load_seconds": round(load_time, 3),
        "execution_seconds": round(elapsed, 3),

        "calls_per_second": round(throughput, 2),

        "successful_calls_per_second": round(
            successful_throughput, 2
        ),

        "average_latency_ms": round(
            statistics.mean(latencies), 4
        ),

        "p95_latency_ms": round(p95, 4),

        "maximum_latency_ms": round(
            max(latencies), 4
        ),

        "initial_memory_mb": round(memory_start, 2),

        "observed_peak_memory_mb": round(
            peak_memory, 2
        ),

        "synthetic_exact_match_percent": round(
            exact_matches / total_calls * 100, 2
        ),

        "errors": errors,

        "status_counts": dict(status_counts),

        "policy_counts": dict(policy_counts),

        "required_calls_per_second": round(
            required_throughput, 4
        ),

        "estimated_daily_capacity": int(
            successful_throughput * 86400
        ),

        "meets_average_throughput_target": (
            successful_throughput >= required_throughput
            and errors == 0
        )
    }

    print("\n" + "=" * 60)
    print("BENCHMARK RESULTS")
    print("=" * 60)

    print(json.dumps(report, indent=4))

    results_dir = ROOT / "results"
    results_dir.mkdir(exist_ok=True)

    output_path = (
        results_dir / f"benchmark_{total_calls}.json"
    )

    with open(
        output_path,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(report, file, indent=4)

    print("\nResults saved to:", output_path)


if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--calls",
        type=int,
        default=100000
    )

    args = parser.parse_args()

    if args.calls <= 0:
        parser.error("--calls must be positive")

    benchmark(args.calls)