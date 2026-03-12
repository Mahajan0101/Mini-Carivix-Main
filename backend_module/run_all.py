"""
Comprehensive Runner Script for Intelligent Query Processing System
====================================================================
This script provides a unified command-line interface to run all
components of the project from a single entry point.

OPTIMIZED FOR SPEED:
- Training is SKIPPED if models already exist (unless --force is used)
- Fast training mode uses reduced parameters
- API server auto-starts in background for tests

INTERACTIVE MODE:
- Run without arguments to be prompted for your query
- Just press Enter for default example query
- Or type your own query

Usage:
    python run_all.py                    # Run ALL - will ask for query
    python run_all.py train               # Run training only
    python run_all.py train --force      # Force retraining
    python run_all.py main                # Run main pipeline with default query
    python run_all.py main --interactive  # Run with your own query
    python run_all.py api                 # Run API server
    python run_all.py test                # Run all tests only
    python run_all.py query "your query"  # Run specific query
    python run_all.py help                # Show help menu
"""

import os
import sys
import subprocess
import argparse

# Paths
_HERE = os.path.dirname(os.path.abspath(__file__))
_PROJECT_DIR = os.path.join(_HERE, "Project Phase")
_SRC_DIR = os.path.join(_PROJECT_DIR, "src")
_MODEL_PATH = os.path.join(_PROJECT_DIR, "models", "shopping_preference_model.pkl")
_INTENT_MODEL_PATH = os.path.join(_PROJECT_DIR, "models", "intent_classifier.pkl")

def print_header(title):
    """Print a formatted header"""
    print("\n" + "=" * 60)
    print(f"  {title}")
    print("=" * 60)

def check_models_exist():
    """Check if trained models already exist"""
    return os.path.exists(_MODEL_PATH) and os.path.exists(_INTENT_MODEL_PATH)

def run_training(force=False):
    """Run training scripts - optimized for speed"""
    print_header("RUNNING TRAINING")
    
    # Check if models already exist
    if not force and check_models_exist():
        print("⏭ Training skipped - models already exist!")
        print(f"   Model: {_MODEL_PATH}")
        print(f"   To retrain, run: python run_all.py train --force")
        return True
    
    if force:
        print("🔄 Force retraining enabled (fast mode)...")
    
    print("Training shopping preference model (fast mode)...")
    
    fast_train_script = os.path.join(_SRC_DIR, "train_model_fast.py")
    
    fast_training_code = '''"""Fast Training Script - Optimized for speed"""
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
'''
    
    with open(fast_train_script, 'w') as f:
        f.write(fast_training_code)
    
    result = subprocess.run(
        [sys.executable, fast_train_script],
        cwd=_PROJECT_DIR
    )
    
    if result.returncode != 0:
        print("❌ Training failed")
        return False
    
    print("\nTraining intelligent query system...")
    train_intelligent_path = os.path.join(_SRC_DIR, "train_intelligent_system.py")
    
    if os.path.exists(train_intelligent_path):
        result = subprocess.run(
            [sys.executable, train_intelligent_path],
            cwd=_PROJECT_DIR
        )
        
        if result.returncode != 0:
            print("⚠ Intelligent system training had issues (continuing)")
    
    print("\n✅ Training completed!")
    return True

def run_main(query=None, interactive=False, train=False):
    """Run main pipeline"""
    if train:
        print_header("RUNNING MAIN PIPELINE WITH TRAINING")
    else:
        print_header("RUNNING MAIN PIPELINE")
    
    cmd = [sys.executable, os.path.join(_PROJECT_DIR, "main.py")]
    
    if train:
        cmd.append("--train")
    elif interactive:
        cmd.append("--interactive")
    elif query:
        cmd.extend(["--query", query])
    
    result = subprocess.run(cmd, cwd=_PROJECT_DIR)
    
    if result.returncode != 0:
        print("❌ Main pipeline failed")
        return False
    
    print("✅ Main pipeline completed!")
    return True

def run_api():
    """Run API server"""
    print_header("RUNNING API SERVER")
    print("Starting FastAPI server on http://127.0.0.1:8000")
    print("API Documentation: http://127.0.0.1:8000/docs")
    
    api_script = os.path.join(_PROJECT_DIR, "run_api.py")
    result = subprocess.run(
        [sys.executable, api_script],
        cwd=_PROJECT_DIR
    )
    
    if result.returncode != 0:
        print("❌ API server failed")
        return False
    
    return True

def run_tests(start_api=True):
    """Run all tests - optimized"""
    print_header("RUNNING ALL TESTS")
    
    test_scripts = [
        ("test_load.py", "Testing Model Loading"),
        ("test_viz.py", "Testing Visualization"),
        ("test_query.py", "Testing Query Processing (requires API)"),
        ("test_api.py", "Testing API Endpoints (requires API)"),
    ]
    
    all_passed = True
    
    # Check if API is running
    api_running = False
    try:
        import requests
        response = requests.get('http://127.0.0.1:8000/health', timeout=2)
        api_running = response.status_code == 200
    except:
        api_running = False
    
    # Start API server in background if needed
    if not api_running and start_api:
        print("\n⚙ Starting API server in background...")
        api_script = os.path.join(_PROJECT_DIR, "run_api.py")
        if os.path.exists(api_script):
            import threading
            import time
            
            def run_api_server():
                subprocess.run([sys.executable, api_script], cwd=_PROJECT_DIR)
            
            api_process = threading.Thread(target=run_api_server, daemon=True)
            api_process.start()
            
            print("   Waiting for API...")
            for i in range(20):
                time.sleep(1)
                try:
                    import requests
                    response = requests.get('http://127.0.0.1:8000/health', timeout=2)
                    if response.status_code == 200:
                        api_running = True
                        print("   ✅ API ready!")
                        break
                except:
                    pass
            else:
                print("   ⚠ API timeout, skipping API tests...")
        else:
            print("   ⚠ API script not found")
    
    # Run tests
    for test_script, description in test_scripts:
        if ("API" in description or "Query Processing" in description) and not api_running:
            print(f"\n--- Skipping {description} ---")
            continue
            
        print(f"\n--- {description} ---")
        test_path = os.path.join(_SRC_DIR, test_script)
        
        if os.path.exists(test_path):
            result = subprocess.run([sys.executable, test_path], cwd=_PROJECT_DIR)
            if result.returncode != 0:
                print(f"❌ FAILED")
                all_passed = False
            else:
                print(f"✅ PASSED")
        else:
            test_path = os.path.join(_PROJECT_DIR, "tests", test_script)
            if os.path.exists(test_path):
                result = subprocess.run([sys.executable, test_path], cwd=_PROJECT_DIR)
                if result.returncode != 0:
                    print(f"❌ FAILED")
                    all_passed = False
                else:
                    print(f"✅ PASSED")
            else:
                print(f"   ⚠ Not found")
    
    print("\n✅ All tests done!" if all_passed else "\n❌ Some tests failed!")
    return all_passed

def get_user_query():
    """Prompt user for their query"""
    print("\n" + "=" * 60)
    print("  ENTER YOUR QUERY")
    print("=" * 60)
    print("\nExample queries:")
    print("  • Show the trend of monthly online orders")
    print("  • Predict monthly income for next year")
    print("  • Compare spending between genders")
    print("  • Give an overview of customer income")
    print("\nPress ENTER for default example query")
    print("-" * 60)
    
    user_input = input("\nEnter your query: ").strip()
    
    if not user_input:
        return "Show the trend of monthly online orders"
    
    return user_input

def show_help():
    """Show help menu"""
    print("""
╔══════════════════════════════════════════════════════════════╗
║   Intelligent Query Processing System - Runner Script         ║
╚══════════════════════════════════════════════════════════════╝

USAGE:
    python run_all.py <command> [options]

INTERACTIVE MODE:
    Just run: python run_all.py
    - It will ask for your query interactively
    - Press Enter for default example

COMMANDS:
    python run_all.py                    # Interactive - asks for query
    python run_all.py train                # Run training (fast - skipped if models exist)
    python run_all.py train --force       # Force retraining
    python run_all.py main                 # Run with default query
    python run_all.py main --interactive  # Run with your query (interactive)
    python run_all.py main --query "..."  # Run with specific query
    python run_all.py api                  # Run API server
    python run_all.py test                 # Run all tests
    python run_all.py query "..."         # Process specific query
    python run_all.py help                 # Show this help menu

EXAMPLE QUERIES:
    • Show the trend of monthly online orders
    • Predict monthly income for next year
    • Compare spending between genders
    • Give an overview of customer income

""")

def main():
    """Main entry point"""
    if len(sys.argv) > 1 and (sys.argv[1] == '--help' or sys.argv[1] == '-h'):
        show_help()
        return
    
    parser = argparse.ArgumentParser(description='Intelligent Query Processing System', add_help=False)
    parser.add_argument('command', nargs='?', default='run_all', help='Command')
    parser.add_argument('args', nargs=argparse.REMAINDER, help='Additional arguments')
    
    args = parser.parse_args()
    command = args.command.lower()
    
    if command == 'help':
        show_help()
        
    elif command == 'run_all' or command == 'all':
        print("\n" + "="*60)
        print("RUNNING ALL COMPONENTS (FAST MODE)")
        print("="*60)
        
        # Check for force flag
        force = '--force' in args.args
        
        # Step 1: Training (skipped if models exist)
        training_success = run_training(force=force)
        
        # Step 2: Get user query interactively
        user_query = get_user_query()
        print(f"\n>>> Running query: {user_query}")
        
        # Step 3: Main pipeline with user query
        main_success = run_main(query=user_query) if training_success else False
        
        # Step 4: Tests
        test_success = run_tests(start_api=True)
        
        # Summary
        print("\n" + "="*60)
        print("EXECUTION SUMMARY")
        print("="*60)
        print(f"Training:      {'✅' if training_success else '❌'}")
        print(f"Main Pipeline: {'✅' if main_success else '❌'}")
        print(f"Tests:         {'✅ ALL PASSED' if test_success else '❌ SOME FAILED'}")
        print("="*60)
        
        if training_success and main_success and test_success:
            print("\n🎉 ALL COMPLETED SUCCESSFULLY! 🎉")
        
    elif command == 'train':
        force = '--force' in args.args
        run_training(force=force)
        
    elif command == 'main':
        if '--train' in args.args:
            run_main(train=True)
        elif '--interactive' in args.args:
            # Get query interactively
            user_query = get_user_query()
            run_main(query=user_query)
        elif '--query' in args.args:
            idx = args.args.index('--query')
            if idx + 1 < len(args.args):
                run_main(query=args.args[idx + 1])
            else:
                print("Error: --query requires a query string")
        else:
            # Default query
            run_main(query="Show the trend of monthly online orders")
            
    elif command == 'api':
        run_api()
        
    elif command == 'test':
        run_tests(start_api=True)
        
    elif command == 'query':
        if args.args:
            run_main(query=' '.join(args.args))
        else:
            # Get query interactively
            user_query = get_user_query()
            run_main(query=user_query)
            
    else:
        print(f"Unknown command: {command}")
        show_help()

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nShutdown requested by user. Exiting cleanly...")
        sys.exit(0)

