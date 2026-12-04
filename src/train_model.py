import pandas as pd
import joblib

from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.metrics import classification_report, confusion_matrix


ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data" / "civil_comments.csv"
MODEL_DIR = ROOT / "models"

MODEL_DIR.mkdir(exist_ok=True)

df = pd.read_csv(DATA_PATH)

df = df.dropna(subset=["text", "threat", "insult"])
df = df.drop_duplicates(subset=["text"])

print("Total unique records:", len(df))


def train_model(label):

    print(f"\n===== TRAINING {label.upper()} MODEL =====")

    X = df["text"].astype(str)
    y = (df[label] >= 0.5).astype(int)

    print("Class distribution:")
    print(y.value_counts())

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.2,
        random_state=42,
        stratify=y
    )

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
    print(
        classification_report(
            y_test,
            predictions,
            zero_division=0
        )
    )

    print("Confusion Matrix:")
    print(confusion_matrix(y_test, predictions))

    model_path = MODEL_DIR / f"{label}_model.joblib"

    joblib.dump(model, model_path)

    print("Model saved:", model_path)


if __name__ == "__main__":

    train_model("threat")
    train_model("insult")

    print("\nModel training completed successfully")