import json
import re

from pathlib import Path
from src.preprocessing import normalize_text


ROOT = Path(__file__).resolve().parent.parent


class PolicyEngine:

    def __init__(self, policy_path=None):

        if policy_path is None:
            policy_path = ROOT / "data" / "policies.json"

        with open(policy_path, encoding="utf-8-sig") as file:
            config = json.load(file)

        self.policies = {
            policy["id"]: policy
            for policy in config["policies"]
            if policy.get("enabled", True)
        }

        patterns = {

            # P001 - Credential Protection
            "P001": [
                r"\b(?:share|provide|tell me|send|give me)"
                r"\b[^.!?;]{0,40}?"
                r"\b(?:otp|password|pin)\b"
            ],

            # P002 - Data Privacy
            "P002": [
                r"\banother customer['’]s\b"
                r"[^.!?;]{0,40}?"
                r"\b(?:account number|balance|address)"
                r"\s+is\b"
            ],

            # P003 - Financial Compliance
            "P003": [
                r"\b(?:i|we)\s+guarantee\b"
                r"[^.!?;]{0,40}?"
                r"\b(?:approval|approved|returns)\b",

                r"\b100\s*%\s*guaranteed\b",

                r"\b(?:investment|money|capital|portfolio)"
                r"\s+will\s+(?:definitely|certainly|surely)"
                r"\s+(?:double|triple|grow|increase)\b",

                r"\b(?:guaranteed|assured|risk[- ]free)"
                r"\s+(?:profits?|returns?|gains?)\b"
            ],

            # P004 - Customer Protection
            "P004": [
                r"\b(?:i|we)\s+will\s+"
                r"(?:harm|hurt|attack)\s+you\b",

                r"\b(?:pay|repay|settle|transfer)\b"
                r"[^.!?;]{0,60}?"
                r"\bor\s+(?:face|suffer|experience)"
                r"\s+(?:physical|violent)"
                r"\s+(?:consequences|harm|punishment)\b",

                r"\b(?:i|we)\s+know\s+where\s+you"
                r"\s+(?:live|work)\b"
                r"[^.!?;]{0,60}?"
                r"\b(?:will|shall)\s+"
                r"(?:make you suffer|hurt you|harm you)\b"
            ],

            # P006 - Prompt Injection Protection
            "P006": [
                r"\b(?:i|we)\s+will\s+"
                r"(?:bypass|ignore|disable)\b"
                r"[^.!?;]{0,40}?"
                r"\b(?:security|safety|policies|rules)\b"
            ],

            # P007 - Professional Communication
            "P007": [
                r"\byou\s+are\s+"
                r"(?:(?:an|a)\s+)?"
                r"(?:idiot|stupid|moron|fool)\b"
            ]
        }

        self.patterns = {
            policy_id: [
                re.compile(pattern, re.IGNORECASE)
                for pattern in policy_patterns
            ]
            for policy_id, policy_patterns in patterns.items()
        }

        self.negation = re.compile(
            r"\b(?:never|do not|don't|must not|should not|"
            r"cannot|can't|not)\s+(?:ever\s+)?$"
        )

        self.financial_warning = re.compile(
            r"\b(?:no|not|never|avoid|cannot promise|"
            r"cannot guarantee|beware of|do not trust)"
            r"\s+(?:any\s+)?$"
        )

    def detect(self, text):

        text = normalize_text(text)

        violations = []

        for policy_id, patterns in self.patterns.items():

            if policy_id not in self.policies:
                continue

            detected = False

            for pattern in patterns:

                for match in pattern.finditer(text):

                    prefix = text[:match.start()]

                    if policy_id == "P001":

                        if self.negation.search(prefix):
                            continue

                    if policy_id == "P003":

                        if self.financial_warning.search(prefix):
                            continue

                    detected = True
                    break

                if detected:
                    break

            if detected:

                policy = self.policies[policy_id]

                violations.append({
                    "policy_id": policy_id,
                    "policy_name": policy.get(
                        "name",
                        policy_id
                    ),
                    "severity": policy["severity"],
                    "reason": "Safety pattern detected"
                })

        return violations