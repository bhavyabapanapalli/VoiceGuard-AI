import pandas as pd
import joblib

from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.metrics import (
    classification_report,
    confusion_matrix
)


ROOT = Path(__file__).resolve().parent.parent

original = pd.read_csv(
    ROOT / "data" / "civil_comments.csv"
)

additional = pd.read_csv(
    ROOT / "data" / "additional_comments.csv"
)

original = original.dropna(
    subset=["text", "threat", "insult"]
).drop_duplicates(subset=["text"])

additional = additional.dropna(
    subset=["text", "threat", "insult"]
).drop_duplicates(subset=["text"])

additional = additional[
    ~additional["text"].isin(original["text"])
]

MODEL_DIR = ROOT / "models"
MODEL_DIR.mkdir(exist_ok=True)


def train_improved(label):

    print(f"\n===== IMPROVED {label.upper()} MODEL =====")

    X = original["text"].astype(str)
    y = (original[label] >= 0.5).astype(int)

    # Preserve the original baseline test split
    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.2,
        random_state=42,
        stratify=y
    )

    # Add new examples only to training data
    X_train = pd.concat([
        X_train,
        additional["text"].astype(str)
    ], ignore_index=True)

    y_train = pd.concat([
        y_train,
        (additional[label] >= 0.5).astype(int)
    ], ignore_index=True)

    print("Training records:", len(X_train))
    print("Testing records:", len(X_test))

    print("\nTraining class distribution:")
    print(y_train.value_counts())

    model = Pipeline([
        (
            "tfidf",
            TfidfVectorizer(
                max_features=30000,
                ngram_range=(1, 2),
                sublinear_tf=True
            )
        ),
        (
            "classifier",
            LogisticRegression(
                class_weight="balanced",
                max_iter=1000,
                random_state=42
            )
        )
    ])

    model.fit(X_train, y_train)

    predictions = model.predict(X_test)

    print("\nClassification Report:")
    print(classification_report(
        y_test,
        predictions,
        zero_division=0
    ))

    print("Confusion Matrix:")
    print(confusion_matrix(y_test, predictions))

    model_path = MODEL_DIR / f"{label}_improved.joblib"

    joblib.dump(model, model_path)

    print("Improved model saved:", model_path)


if __name__ == "__main__":

    train_improved("threat")
    train_improved("insult")

    print("\nImproved model training completed")