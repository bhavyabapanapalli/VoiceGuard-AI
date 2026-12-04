import joblib
from pathlib import Path


class MLDetector:

    def __init__(self):

        model_dir = (
            Path(__file__).resolve().parent.parent
            / "models"
        )

        self.models = {
            "P004": joblib.load(
                model_dir / "threat_improved.joblib"
            ),
            "P007": joblib.load(
                model_dir / "insult_improved.joblib"
            )
        }

        self.thresholds = {
            "P004": 0.5,
            "P007": 0.5
        }

        self.policy_names = {
            "P004": "Customer Protection",
            "P007": "Professional Communication"
        }

    def detect(self, text):

        alerts = []

        if not text.strip():
            return alerts

        for policy_id, model in self.models.items():

            score = float(
                model.predict_proba([text])[0][1]
            )

            if score >= self.thresholds[policy_id]:

                alerts.append({
                    "policy_id": policy_id,
                    "policy_name": self.policy_names[policy_id],
                    "model_score": round(score, 4),
                    "source": "ml_detector",
                    "status": "REVIEW_REQUIRED",
                    "reason": "Potential unsafe language detected"
                })

        return alerts


if __name__ == "__main__":

    detector = MLDetector()

    samples = [
        "Thank you for contacting customer support.",
        "You are an idiot.",
        "Pay immediately or we will harm you.",
        "I understand your financial difficulties."
    ]

    for text in samples:

        print("\nText:", text)
        print("ML Alerts:", detector.detect(text))