import json
import sys
import random
import tempfile
import os
import psutil

from pathlib import Path
from time import perf_counter
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.continuous_auditor import ContinuousAuditor
from benchmarks.benchmark import generate_call


def run_benchmark(total_calls=10000):

    rng = random.Random(42)
    process = psutil.Process(os.getpid())

    with tempfile.TemporaryDirectory() as temp:

        input_path = Path(temp) / "scale_calls.jsonl"
        db_path = Path(temp) / "scale_audit.db"

        print(f"Generating {total_calls:,} synthetic calls...")

        with open(input_path, "w", encoding="utf-8") as file:

            for index in range(total_calls):
                call = generate_call(index, rng)
                file.write(json.dumps(call) + "\n")

        print("Initializing continuous auditor...")

        auditor = ContinuousAuditor(
            workers=4,
            batch_size=100,
            db_path=db_path
        )

        memory_before = process.memory_info().rss / 1024**2

        print("Starting end-to-end benchmark...")

        start = perf_counter()

        report = auditor.process_file(input_path)

        elapsed = perf_counter() - start

        memory_after = process.memory_info().rss / 1024**2

        throughput = report["processed"] / elapsed

        required_100k = 100000 / 86400
        required_1m = 1000000 / 86400

        report.update({
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "workers": 4,
            "batch_size": 100,
            "memory_before_mb": round(memory_before, 2),
            "memory_after_mb": round(memory_after, 2),
            "database_size_mb": round(
                db_path.stat().st_size / 1024**2, 2
            ),
            "required_100k_calls_per_second": round(required_100k, 4),
            "required_1m_calls_per_second": round(required_1m, 4),
            "estimated_daily_capacity": int(throughput * 86400),
            "meets_10x_average_throughput": (
                throughput >= required_1m
                and report["errors"] == 0
                and report["rejected"] == 0
                and report["processed"] == total_calls
            )
        })

        output = ROOT / "results" / "scalability_benchmark.json"

        output.parent.mkdir(exist_ok=True)

        with open(output, "w", encoding="utf-8") as file:
            json.dump(report, file, indent=4)

        print("\nSCALABILITY BENCHMARK RESULTS")
        print("=" * 50)
        print(json.dumps(report, indent=4))
        print("\nSaved to:", output)


if __name__ == "__main__":
    run_benchmark()
