"""Fast Training Script - Optimized for speed"""
import pandas as pd
import pickle
import json
import os
import warnings
warnings.filterwarnings('ignore')

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, confusion_matrix

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(SCRIPT_DIR)
DATA_PATH = os.path.join(PROJECT_ROOT, "data", "cleaned_data.csv")
MODEL_PATH = os.path.join(PROJECT_ROOT, "models", "shopping_preference_model.pkl")
METRICS_PATH = os.path.join(PROJECT_ROOT, "reports", "model_metrics.json")

print("Loading data...")
df = pd.read_csv(DATA_PATH)
print(f"Data loaded: {len(df)} rows")

df["gender"] = df["gender"].map({"Male": 0, "Female": 1, "Other": 2})
df["city_tier"] = df["city_tier"].map({"Tier 1": 1, "Tier 2": 2, "Tier 3": 3})
df["shopping_preference"] = df["shopping_preference"].map({"Online": 0, "Hybrid": 1, "Store": 2})

X = df.drop("shopping_preference", axis=1)
y = df["shopping_preference"]
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

print(f"Training: {len(X_train)} | Test: {len(X_test)}")

print("Training RandomForest (fast)...")
model = RandomForestClassifier(
    n_estimators=80, max_depth=10, min_samples_split=5,
    class_weight='balanced', random_state=42, n_jobs=-1
)
model.fit(X_train, y_train)

y_pred = model.predict(X_test)
accuracy = accuracy_score(y_test, y_pred)
print(f"Accuracy: {accuracy:.4f}")

os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
with open(MODEL_PATH, "wb") as f:
    pickle.dump(model, f)
print(f"Model saved: {MODEL_PATH}")

metrics = {"accuracy": accuracy, "confusion_matrix": confusion_matrix(y_test, y_pred).tolist()}
os.makedirs(os.path.dirname(METRICS_PATH), exist_ok=True)
with open(METRICS_PATH, "w") as f:
    json.dump(metrics, f, indent=4)
print("Training complete!")
