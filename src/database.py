from contextlib import closing
import sqlite3
import json

from pathlib import Path
from datetime import datetime, timezone


ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "data" / "voiceguard.db"


class AuditDatabase:

    def __init__(self, db_path=DB_PATH):

        self.db_path = db_path
        self.initialize_database()

    def connect(self):

        return sqlite3.connect(
            self.db_path,
            timeout=30
        )

    def initialize_database(self):

        with closing(self.connect()) as conn, conn:

            conn.execute("PRAGMA journal_mode=WAL")

            conn.execute("""
                CREATE TABLE IF NOT EXISTS audit_results (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    call_id TEXT NOT NULL UNIQUE,
                    agent_id TEXT,
                    status TEXT NOT NULL,
                    violation_count INTEGER,
                    ml_alert_count INTEGER,
                    violations TEXT,
                    ml_alerts TEXT,
                    audited_at TEXT
                )
            """)

            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_status
                ON audit_results(status)
            """)

            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_agent
                ON audit_results(agent_id)
            """)

    def save_result(self, result):

        with closing(self.connect()) as conn, conn:

            conn.execute("""
                INSERT INTO audit_results (
                    call_id,
                    agent_id,
                    status,
                    violation_count,
                    ml_alert_count,
                    violations,
                    ml_alerts,
                    audited_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)

                ON CONFLICT(call_id) DO UPDATE SET
                    agent_id = excluded.agent_id,
                    status = excluded.status,
                    violation_count = excluded.violation_count,
                    ml_alert_count = excluded.ml_alert_count,
                    violations = excluded.violations,
                    ml_alerts = excluded.ml_alerts,
                    audited_at = excluded.audited_at
            """, (
                result["call_id"],
                result["agent_id"],
                result["status"],
                result["violation_count"],
                result["ml_alert_count"],
                json.dumps(result["violations"]),
                json.dumps(result["ml_alerts"]),
                datetime.now(timezone.utc).isoformat()
            ))

    def get_all_results(self):

        with closing(self.connect()) as conn, conn:

            conn.row_factory = sqlite3.Row

            rows = conn.execute("""
                SELECT * FROM audit_results
                ORDER BY audited_at DESC
            """).fetchall()

            return [dict(row) for row in rows]

    def get_summary(self):

        with closing(self.connect()) as conn, conn:

            total = conn.execute("""
                SELECT COUNT(*) FROM audit_results
            """).fetchone()[0]

            rows = conn.execute("""
                SELECT status, COUNT(*)
                FROM audit_results
                GROUP BY status
            """).fetchall()

            counts = {
                "PASS": 0,
                "FAIL": 0,
                "REVIEW": 0
            }

            counts.update(dict(rows))

            return {
                "total_calls": total,
                "passed": counts["PASS"],
                "failed": counts["FAIL"],
                "review_required": counts["REVIEW"]
            }


if __name__ == "__main__":

    database = AuditDatabase()

    print("Database initialized successfully")
    print("Database location:", DB_PATH)
    print("Audit summary:", database.get_summary())
