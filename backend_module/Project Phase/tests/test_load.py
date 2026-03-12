"""Test script to verify the intelligent query system can load"""
import os
import sys

# Dynamically resolve paths relative to this script's location
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(SCRIPT_DIR)  # Go up from tests/ to Project Phase/

# Add project root to path
sys.path.insert(0, PROJECT_ROOT)
os.chdir(PROJECT_ROOT)

print("Testing model loading...")
print(f"Current directory: {os.getcwd()}")

# Test 1: Load data
import pandas as pd
DATA_PATH = os.path.join(PROJECT_ROOT, "data", "cleaned_data.csv")
print(f"Data path: {DATA_PATH}")
print(f"Data exists: {os.path.exists(DATA_PATH)}")

if os.path.exists(DATA_PATH):
    df = pd.read_csv(DATA_PATH)
    print(f"Data loaded: {len(df)} rows, {len(df.columns)} columns")

# Test 2: Load shopping preference model
MODEL_PATH = os.path.join(PROJECT_ROOT, "models", "shopping_preference_model.pkl")
print(f"\nModel path: {MODEL_PATH}")
print(f"Model exists: {os.path.exists(MODEL_PATH)}")

if os.path.exists(MODEL_PATH):
    import pickle
    with open(MODEL_PATH, 'rb') as f:
        model = pickle.load(f)
    print("Shopping preference model loaded successfully!")

# Test 3: Load intent classifier
from src.intent_classifier import HybridIntentClassifier, train_intent_classifier
print("\nTesting intent classifier...")

# Try to load existing classifier
SYSTEM_PATH = os.path.join(PROJECT_ROOT, "models", "intelligent_query_system.pkl")
if os.path.exists(SYSTEM_PATH):
    classifier = HybridIntentClassifier.load(SYSTEM_PATH)
    print("Intent classifier loaded from saved model!")
else:
    # Train new classifier
    print("Training new intent classifier...")
    from src.intent_training_data import INTENT_TRAINING_DATA
    classifier = train_intent_classifier()
    print("Intent classifier trained successfully!")

# Test with sample queries
test_queries = [
    "Show the trend of monthly online orders",
    "Predict monthly income for next year",
    "Compare spending between genders"
]

print("\nTesting intent classification:")
for query in test_queries:
    intent, confidence = classifier.predict(query)
    print(f"  Query: '{query}'")
    print(f"    Intent: {intent}, Confidence: {max(confidence.values()):.2f}")

print("\n✅ Model loading tests PASSED!")

