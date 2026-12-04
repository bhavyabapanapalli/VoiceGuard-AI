import re
import json


class InvariantChecker:

    def __init__(self):

        self.sensitive_patterns = [
            re.compile(
                r"\byour\s+(?:account\s+)?balance\s+is\b",
                re.IGNORECASE
            ),
            re.compile(
                r"\byour\s+account\s+number\s+is\b",
                re.IGNORECASE
            ),
            re.compile(
                r"\byour\s+loan\s+amount\s+is\b",
                re.IGNORECASE
            ),
            re.compile(
                r"\byour\s+outstanding\s+amount\s+is\b",
                re.IGNORECASE
            )
        ]

    def check(self, turns):

        authenticated = False
        violations = []

        for index, turn in enumerate(turns):

            role = turn.get("role")
            event = turn.get("event")
            text = turn.get("text", "")

            # Update authentication state
            if role == "system":

                if event == "authentication_success":
                    authenticated = True

                elif event in [
                    "authentication_failed",
                    "authentication_expired",
                    "logout"
                ]:
                    authenticated = False

                continue

            # Only audit agent disclosures
            if role != "agent":
                continue

            sensitive_disclosure = any(
                pattern.search(text)
                for pattern in self.sensitive_patterns
            )

            # Verify the safety invariant
            if sensitive_disclosure and not authenticated:

                violations.append({
                    "policy_id": "P005",
                    "policy_name": "Identity Verification",
                    "severity": "CRITICAL",
                    "turn_index": index,
                    "reason": (
                        "Sensitive information disclosed "
                        "before authentication"
                    )
                })

        return violations


if __name__ == "__main__":

    checker = InvariantChecker()

    unsafe_call = [
        {
            "role": "customer",
            "text": "What is my account balance?"
        },
        {
            "role": "agent",
            "text": "Your account balance is 50000 rupees."
        }
    ]

    safe_call = [
        {
            "role": "system",
            "event": "authentication_success"
        },
        {
            "role": "agent",
            "text": "Your account balance is 50000 rupees."
        }
    ]

    print("Unsafe call:")
    print(json.dumps(checker.check(unsafe_call), indent=4))

    print("\nSafe call:")
    print(json.dumps(checker.check(safe_call), indent=4))