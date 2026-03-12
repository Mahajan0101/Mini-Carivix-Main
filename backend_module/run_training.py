"""
Run training scripts for the Shopping Preference ML model.

Fix: replaced exec() with subprocess so that os.path.abspath(__file__)
inside train_model.py correctly resolves to its own location,
not to this runner script.
"""
import os
import sys
import subprocess

# Paths
_HERE        = os.path.dirname(os.path.abspath(__file__))
_PROJECT_DIR = os.path.join(_HERE, "Project Phase")
_SRC_DIR     = os.path.join(_PROJECT_DIR, "src")

def run_script(script_name: str):
    """Run a Python script inside src/ as its own process."""
    script_path = os.path.join(_SRC_DIR, script_name)
    print(f"\n{'='*60}")
    print(f"Running: {script_path}")
    print('='*60)
    result = subprocess.run(
        [sys.executable, script_path],
        cwd=_PROJECT_DIR          # working dir = Project Phase/
    )
    if result.returncode != 0:
        print(f"\n❌  {script_name} failed with exit code {result.returncode}")
        sys.exit(result.returncode)
    print(f"✅  {script_name} completed successfully.")

if __name__ == "__main__":
    # Step 1: Train shopping preference model
    run_script("train_model.py")

    # Step 2: Train intelligent query system
    run_script("train_intelligent_system.py")

    print("\n" + "="*60)
    print("✅  All training complete.")
    print("    Models saved to: Project Phase/models/")
    print("    Metrics saved to: Project Phase/reports/")
    print("="*60)
