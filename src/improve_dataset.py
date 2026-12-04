from datasets import load_dataset
from pathlib import Path
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent

original = pd.read_csv(
    ROOT / "data" / "civil_comments.csv"
)

existing_texts = set(original["text"])

dataset = load_dataset(
    "google/civil_comments",
    split="train",
    streaming=True,
    revision="f2970eb3a55777454c94069077cc8d9b5866312d"
)

records = []
threat_count = 0
insult_count = 0
scanned = 0

print("Collecting additional positive examples...")

for row in dataset:

    scanned += 1

    text = row["text"]

    if text in existing_texts:
        continue

    is_threat = row["threat"] >= 0.5
    is_insult = row["insult"] >= 0.5

    if (
        (is_threat and threat_count < 500)
        or
        (is_insult and insult_count < 2000)
    ):

        records.append({
            "text": text,
            "toxicity": row["toxicity"],
            "threat": row["threat"],
            "insult": row["insult"]
        })

        existing_texts.add(text)

        threat_count += int(is_threat)
        insult_count += int(is_insult)

    if scanned % 50000 == 0:
        print(
            f"Scanned: {scanned} | "
            f"Threats: {threat_count} | "
            f"Insults: {insult_count}"
        )

    if threat_count >= 500 and insult_count >= 2000:
        break

additional = pd.DataFrame(
    records,
    columns=["text", "toxicity", "threat", "insult"]
)

additional.to_csv(
    ROOT / "data" / "additional_comments.csv",
    index=False
)

print("\n===== ADDITIONAL DATASET SUMMARY =====")
print("Records scanned:", scanned)
print("Additional records:", len(additional))
print("Additional threats:", threat_count)
print("Additional insults:", insult_count)
print("Dataset saved successfully")