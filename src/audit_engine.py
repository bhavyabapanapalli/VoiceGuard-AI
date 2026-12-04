from src.policy_engine import PolicyEngine
from src.invariant_checker import InvariantChecker
from src.ml_detector import MLDetector


class AuditEngine:

    def __init__(self):

        self.policy_engine = PolicyEngine()
        self.invariant_checker = InvariantChecker()
        self.ml_detector = MLDetector()

    def audit_call(self, call):

        violations = []
        ml_alerts = []

        turns = call.get("turns", [])

        # 1. Rule-based and ML detection
        for index, turn in enumerate(turns):

            if turn.get("role") != "agent":
                continue

            text = turn.get("text", "")

            # Rule Engine
            detected = self.policy_engine.detect(text)

            for violation in detected:

                violation["turn_index"] = index
                violation["source"] = "rule_engine"

                violations.append(violation)

            # ML Detector
            alerts = self.ml_detector.detect(text)

            for alert in alerts:

                alert["turn_index"] = index

                ml_alerts.append(alert)

        # 2. Invariant Verification
        invariant_violations = (
            self.invariant_checker.check(turns)
        )

        for violation in invariant_violations:

            violation["source"] = "invariant_checker"

            violations.append(violation)

        # 3. Remove redundant ML alerts
        confirmed = {
            (v["policy_id"], v["turn_index"])
            for v in violations
        }

        ml_alerts = [
            alert for alert in ml_alerts
            if (
                alert["policy_id"],
                alert["turn_index"]
            ) not in confirmed
        ]

        # 4. Final Audit Decision
        if violations:
            status = "FAIL"

        elif ml_alerts:
            status = "REVIEW"

        else:
            status = "PASS"

        # 5. Audit Report
        return {
            "call_id": call.get("call_id"),
            "agent_id": call.get("agent_id"),
            "status": status,
            "violation_count": len(violations),
            "ml_alert_count": len(ml_alerts),
            "violations": violations,
            "ml_alerts": ml_alerts
        }