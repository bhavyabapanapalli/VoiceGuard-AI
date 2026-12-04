import argparse
import json
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from time import perf_counter

from src.audit_engine import AuditEngine
from src.database import AuditDatabase


VALID_EVENTS = {
    "authentication_success",
    "authentication_failed",
    "authentication_expired",
    "logout"
}


def validate_call(call):

    if not isinstance(call, dict):
        raise ValueError("Call must be a JSON object")

    for field in ("call_id", "agent_id"):
        value = call.get(field)

        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"Invalid {field}")

    turns = call.get("turns")

    if not isinstance(turns, list) or not turns:
        raise ValueError("Missing or empty transcript")

    agent_turns = 0

    for turn in turns:

        if not isinstance(turn, dict):
            raise ValueError("Invalid transcript turn")

        role = turn.get("role")

        if role not in ("agent", "customer", "system"):
            raise ValueError("Invalid speaker role")

        if role == "system":

            if turn.get("event") not in VALID_EVENTS:
                raise ValueError("Invalid system event")

        else:

            text = turn.get("text")

            if not isinstance(text, str) or not text.strip():
                raise ValueError("Invalid transcript text")

            if "event" in turn:
                raise ValueError("Untrusted authentication event")

            if role == "agent":
                agent_turns += 1

    if agent_turns == 0:
        raise ValueError("No agent messages found")

    return call


class ContinuousAuditor:

    def __init__(self, workers=4, batch_size=100, db_path=None):

        if workers < 1 or batch_size < 1:
            raise ValueError("Workers and batch size must be positive")

        self.engine = AuditEngine()

        self.database = (
            AuditDatabase()
            if db_path is None
            else AuditDatabase(db_path)
        )

        self.workers = workers
        self.batch_size = batch_size

    def audit_safely(self, item):

        line_number, call = item

        try:
            result = self.engine.audit_call(call)
            return line_number, result, None

        except Exception as error:
            return line_number, None, type(error).__name__

    def process_batch(self, executor, batch, stats):

        for line_number, result, error in executor.map(
            self.audit_safely, batch
        ):

            if error:
                stats["errors"] += 1
                print(f"Line {line_number}: Audit error ({error})")
                continue

            try:
                self.database.save_result(result)

            except Exception as error:
                stats["errors"] += 1
                print(
                    f"Line {line_number}: "
                    f"Storage error ({type(error).__name__})"
                )
                continue

            stats["processed"] += 1
            stats[result["status"]] += 1

    def process_file(self, file_path):

        stats = Counter({
            "received": 0,
            "processed": 0,
            "PASS": 0,
            "FAIL": 0,
            "REVIEW": 0,
            "rejected": 0,
            "errors": 0
        })

        batch = []
        start = perf_counter()

        with ThreadPoolExecutor(
            max_workers=self.workers
        ) as executor:

            with open(
                file_path, "r", encoding="utf-8-sig"
            ) as file:

                for line_number, line in enumerate(file, 1):

                    if not line.strip():
                        continue

                    stats["received"] += 1

                    try:
                        call = validate_call(json.loads(line))

                    except (ValueError, TypeError):
                        stats["rejected"] += 1
                        print(f"Line {line_number}: Invalid call")
                        continue

                    batch.append((line_number, call))

                    if len(batch) >= self.batch_size:

                        self.process_batch(
                            executor, batch, stats
                        )

                        batch.clear()

                if batch:
                    self.process_batch(
                        executor, batch, stats
                    )

        elapsed = perf_counter() - start

        report = dict(stats)

        report["execution_seconds"] = round(elapsed, 4)

        report["calls_per_second"] = round(
            stats["processed"] / max(elapsed, 0.000001),
            2
        )

        return report


if __name__ == "__main__":

    parser = argparse.ArgumentParser(
        description="VoiceGuard AI Continuous Auditor"
    )

    parser.add_argument("--input", required=True)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--batch-size", type=int, default=100)
    parser.add_argument("--db", default=None)

    args = parser.parse_args()

    if not Path(args.input).is_file():
        parser.error("Input file does not exist")

    if args.workers < 1 or args.batch_size < 1:
        parser.error("Workers and batch size must be positive")

    auditor = ContinuousAuditor(
        workers=args.workers,
        batch_size=args.batch_size,
        db_path=args.db
    )

    report = auditor.process_file(args.input)

    print("\nCONTINUOUS AUDIT REPORT")
    print("=" * 45)
    print(json.dumps(report, indent=4))

    if report["errors"] or report["rejected"]:
        raise SystemExit(1)
