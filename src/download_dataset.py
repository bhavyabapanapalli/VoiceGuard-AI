from datasets import load_dataset
from pathlib import Path
import pandas as pd


DATA_DIR = Path(__file__).resolve().parent.parent / "data"

DATA_DIR.mkdir(parents=True, exist_ok=True)

print("Loading Civil Comments dataset...")

dataset = load_dataset(
    "google/civil_comments",
    split="train",
    streaming=True
)

dataset = dataset.shuffle(
    seed=42,
    buffer_size=10000
)

records = []

print("Collecting 20,000 records...")

for row in dataset.take(20000):

    records.append({
        "text": row["text"],
        "toxicity": row["toxicity"],
        "threat": row["threat"],
        "insult": row["insult"]
    })

    if len(records) % 2000 == 0:
        print(f"Collected {len(records)} records")

df = pd.DataFrame(records)

df.to_csv(
    DATA_DIR / "civil_comments.csv",
    index=False
)

print("\n===== DATASET SUMMARY =====")
print("Dataset downloaded successfully")
print("Total records:", len(df))
print("Toxic examples:", (df["toxicity"] >= 0.5).sum())
print("Threat examples:", (df["threat"] >= 0.5).sum())
print("Insult examples:", (df["insult"] >= 0.5).sum())
print("Saved to: data/civil_comments.csv")