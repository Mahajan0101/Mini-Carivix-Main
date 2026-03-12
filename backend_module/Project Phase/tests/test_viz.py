#!/usr/bin/env python
"""
Quick test script for visualization generator.

Fixes applied:
  1. shopping_preference sample data used 'Both' — corrected to 'Hybrid'
     (matches actual dataset values: Online / Hybrid / Store)
  2. Import path now resolves dynamically so the script can be run from
     any directory, not just the project root.
"""

import os
import sys

# Dynamically resolve paths relative to this script's location
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))   # tests/
PROJECT_ROOT = os.path.dirname(SCRIPT_DIR)                  # Project Phase/
sys.path.insert(0, PROJECT_ROOT)

from visualization.visualization_generator import VisualizationGenerator
import pandas as pd
import numpy as np

print("Testing Visualization Generator...")

# ── Sample data (matches real dataset values) ──────────────────────────────
np.random.seed(42)
sample_data = pd.DataFrame({
    'monthly_income':        np.random.randint(30000, 100000, 100),
    'monthly_online_orders': np.random.randint(1, 20, 100),
    'avg_online_spend':      np.random.randint(100, 1000, 100),
    'gender':                np.random.choice(['Male', 'Female', 'Other'], 100),
    'city_tier':             np.random.choice(['Tier 1', 'Tier 2', 'Tier 3'], 100),
    # Fix: was ['Online', 'Store', 'Both'] — 'Both' does not exist in dataset
    'shopping_preference':   np.random.choice(['Online', 'Store', 'Hybrid'], 100),
})

generator = VisualizationGenerator()

# ── Test cases ──────────────────────────────────────────────────────────────
test_cases = [
    ("Bar Chart",    ['gender', 'monthly_income'],          "Compare"),
    ("Line Chart",   ['monthly_income'],                    "Trend"),
    ("Pie Chart",    ['shopping_preference'],               "Summarise"),
    ("Scatter Plot", ['monthly_income', 'avg_online_spend'],"Compare"),
    ("Histogram",    ['monthly_income'],                    "Summarise"),
    ("Box Plot",     ['gender', 'monthly_income'],          "Compare"),
]

passed = 0
failed = 0

for viz_type, cols, intent in test_cases:
    print(f"\nCreating {viz_type} for intent='{intent}' with columns={cols}")
    try:
        fig = generator.create_visualization(viz_type, sample_data, cols, intent)
        print(f"  ✓ {viz_type} created successfully")
        passed += 1
    except Exception as e:
        print(f"  ✗ Error: {e}")
        import traceback
        traceback.print_exc()
        failed += 1

print(f"\n{'='*40}")
print(f"Results: {passed} passed, {failed} failed")
print("All tests completed!")

