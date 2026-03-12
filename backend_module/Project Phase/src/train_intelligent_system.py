"""
Train Intelligent System - Trains and saves the intent classifier correctly.
"""
import os
import sys

# Add project root and src to path
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(SCRIPT_DIR)
sys.path.insert(0, PROJECT_ROOT)

from src.intent_classifier import train_intent_classifier
from src.unified_pipeline import UnifiedPipeline

class IntelligentQuerySystem:
    """Wrapper class for the unified pipeline as expected by the API"""
    
    @classmethod
    def load(cls, system_path, data_path):
        """Loads the unified pipeline which handles its own component loading"""
        # Ensure the system_path matches what UnifiedPipeline expects (SYSTEM_PATH)
        return UnifiedPipeline(data_path=data_path)

def main():
    print("=" * 60)
    print("TRAINING INTELLIGENT QUERY SYSTEM")
    print("=" * 60)
    
    # Model path
    model_dir = os.path.join(PROJECT_ROOT, "models")
    os.makedirs(model_dir, exist_ok=True)
    model_path = os.path.join(model_dir, "intelligent_query_system.pkl")
    
    print("Training intent classifier with all categories (including Greetings)...")
    classifier = train_intent_classifier()
    
    print(f"Saving system to: {model_path}")
    classifier.save(model_path)
    
    print("\n✅ Success! Intent classifier updated.")
    print(f"Labels included: {classifier.ml_classifier.intent_labels if classifier.is_trained else 'N/A'}")

if __name__ == "__main__":
    main()
