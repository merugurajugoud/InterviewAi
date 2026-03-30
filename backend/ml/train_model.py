"""
Train and serialize the Random Forest model for interview evaluation.
Run from the backend/ directory:
    python ml/train_model.py
"""
import os
import pickle
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, accuracy_score

BASE_DIR = os.path.dirname(__file__)
DATA_PATH = os.path.join(BASE_DIR, "sample_dataset.csv")
MODEL_PATH = os.path.join(BASE_DIR, "model.pkl")
SCALER_PATH = os.path.join(BASE_DIR, "scaler.pkl")

FEATURE_COLS = [
    "keyword_match_score",
    "communication_score",
    "sentiment_score",
    "vocab_richness",
    "filler_ratio",
    "experience_years",
    "education_score",
    "skills_count",
]


def train():
    print("Loading dataset...")
    df = pd.read_csv(DATA_PATH)
    X = df[FEATURE_COLS].values
    y = df["label"].values

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)

    model = RandomForestClassifier(
        n_estimators=100,
        max_depth=6,
        random_state=42,
        class_weight="balanced",
    )
    model.fit(X_train_scaled, y_train)

    y_pred = model.predict(X_test_scaled)
    acc = accuracy_score(y_test, y_pred)
    print(f"\nAccuracy: {acc * 100:.1f}%")
    print(classification_report(y_test, y_pred, target_names=["Rejected", "Selected"]))

    print("\nFeature Importances:")
    for name, imp in zip(FEATURE_COLS, model.feature_importances_):
        print(f"  {name}: {imp:.4f}")

    with open(MODEL_PATH, "wb") as f:
        pickle.dump(model, f)
    with open(SCALER_PATH, "wb") as f:
        pickle.dump(scaler, f)

    print(f"\nModel saved: {MODEL_PATH}")
    print(f"Scaler saved: {SCALER_PATH}")


if __name__ == "__main__":
    train()
