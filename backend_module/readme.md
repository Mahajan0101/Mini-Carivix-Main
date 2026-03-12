# Intelligent Query System - Project Documentation

## Project Overview

This project is an **Intelligent Query Processing System** that combines machine learning with natural language processing to provide:
- Shopping preference prediction
- Natural language query processing
- Automated data visualization
- Business intelligence insights

---

## Technology Stack

| Category | Technology |
|----------|------------|
| **Web Framework** | FastAPI (0.109.0) |
| **ASGI Server** | Uvicorn (0.27.0) |
| **Machine Learning** | scikit-learn (1.4.0) |
| **Data Processing** | pandas (2.1.4), numpy (1.26.3) |
| **Visualization** | matplotlib (3.8.2), seaborn (0.13.1), plotly (5.18.0) |
| **Data Validation** | Pydantic (2.5.3) |
| **Utilities** | python-dotenv, python-multipart |

---

## Directory Structure

```
Project Phase 5/
│
├── readme.md                     # This file
├── requirements.txt               # Python dependencies
├── run_all.py                    # Unified runner (interactive query mode)
├── run_training.py               # Training runner script
│
└── Project Phase/                # Main application folder
    │
    ├── main.py                   # Main pipeline runner
    ├── run_api.py                # API server runner script
    ├── TODO.md                   # Project task list
    │
    ├── api/
    │   └── api_main.py           # FastAPI server entry point
    │
    ├── data/
    │   └── cleaned_data.csv       # Customer shopping behavior dataset (11764 rows)
    │
    ├── models/
    │   ├── shopping_preference_model.pkl  # Trained shopping preference classifier
    │   ├── intent_classifier.pkl          # Trained intent classifier
    │   └── intelligent_query_system.pkl    # Trained query processing system
    │
    ├── nlp/
    │   └── (NLP processing modules)
    │
    ├── outputs/                  # Generated visualization images
    │   ├── visualization_*.png
    │   └── output_*.json
    │
    ├── reports/                  # Model metrics and predictions
    │   ├── model_metrics.json
    │   └── prediction_output.json
    │
    ├── src/                     # Source code
    │   ├── intent_classifier.py          # Intent classification
    │   ├── entity_extractor.py           # Entity extraction from queries
    │   ├── visualization_engine.py        # Visualization type selection
    │   ├── summary_generator.py           # Text summary generation
    │   ├── train_model.py                # Shopping preference model training
    │   ├── train_model_fast.py           # Fast training script
    │   ├── predict.py                    # Prediction script
    │   ├── query_interface.py            # CLI query interface
    │   ├── intent_training_data.py       # Training data for intent classifier
    │   ├── unified_pipeline.py           # Unified processing pipeline
    │   └── __pycache__/                  # Python cache
    │
    ├── tests/                   # Test suite
    │   ├── test_api.py
    │   ├── test_load.py
    │   ├── test_query.py
    │   └── test_viz.py
    │
    └── visualization/           # Visualization module
        ├── __init__.py
        └── (visualization modules)
```

---

## File Descriptions

### Core API Files
| File | Description |
|------|-------------|
| `Project Phase/api/api_main.py` | FastAPI server with REST endpoints |

### Source Code (Project Phase/src/)
| File | Description |
|------|-------------|
| `intent_classifier.py` | Hybrid classifier (TF-IDF + SVM + keyword-based) for intent detection |
| `entity_extractor.py` | Extracts columns, metrics, and filters from queries |
| `visualization_engine.py` | Determines optimal visualization type |
| `summary_generator.py` | Creates human-readable summaries |
| `train_model.py` | Shopping preference model training |
| `train_model_fast.py` | Fast training script |
| `unified_pipeline.py` | Unified processing pipeline |
| `predict.py` | Generates predictions |
| `query_interface.py` | CLI query interface |

### Testing (Project Phase/tests/)
| File | Description |
|------|-------------|
| `test_api.py` | API endpoint tests |
| `test_load.py` | Model loading tests |
| `test_query.py` | Query processing tests |
| `test_viz.py` | Visualization tests |

### Data & Models
| File | Description |
|------|-------------|
| `data/cleaned_data.csv` | Customer behavior dataset (11764 rows, 25 columns) |
| `models/shopping_preference_model.pkl` | Trained classifier (Online/Hybrid/Store) |
| `models/intent_classifier.pkl` | Trained intent classifier |

---

## Commands to Run the Project

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Run with Interactive Query (Recommended)
```bash
python run_all.py
```
This will:
- Run training (fast mode, skipped if models exist)
- **Prompt you to enter your query**
- Process your query and display results
- Run all tests

### 3. Run Specific Commands
```bash
python run_all.py train                # Training only
python run_all.py train --force        # Force retraining
python run_all.py main                 # Run with default query
python run_all.py main --interactive   # Interactive mode
python run_all.py main --query "your query"  # Specific query
python run_all.py api                  # Run API server
python run_all.py test                 # Run all tests
python run_all.py query "your query"  # Process specific query
```

### 4. Run Main Pipeline Directly
```bash
cd Project Phase
python main.py                    # Default query
python main.py --train            # With training
python main.py --interactive      # Interactive mode
python main.py --query "your query"  # Specific query
```

### 5. Run API Server
```bash
cd Project Phase
python run_api.py
```
Then access http://127.0.0.1:8000/docs

---

## Supported Query Intents

1. **Trend** - Show trends over time
   - Example: "Show the trend of monthly online orders"
   
2. **Predict** - Forecast future values
   - Example: "Predict monthly income for next year"
   
3. **Compare** - Compare categories/groups
   - Example: "Compare spending between genders"
   
4. **Summarise** - Provide overview/summary
   - Example: "Give an overview of customer income"

---

## Supported Visualizations

- Bar Chart, Line Chart, Pie Chart, Scatter Plot
- Histogram, Box Plot, Area Chart, Heatmap
- Donut Chart, Stacked Bar, Radar Chart

---

## Dataset Features

The `cleaned_data.csv` contains customer behavior data:

**Demographic:** age, gender, city_tier

**Income & Spending:** monthly_income, avg_online_spend, avg_store_spend

**Online Behavior:** daily_internet_hours, social_media_hours, monthly_online_orders

**Shopping Preferences:** shopping_preference (target: Online/Hybrid/Store), discount_sensitivity, brand_loyalty_score, impulse_buying_score

**Technology:** smartphone_usage_years, tech_savvy_score, online_payment_trust_score

**Delivery:** avg_delivery_days, delivery_fee_sensitivity, free_return_importance

---

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | API root info |
| `/health` | GET | Health check |
| `/predict/shopping-preference` | POST | Predict shopping preference |
| `/process/query` | POST | Process natural language query |

---

## Quick Start

```bash
# Run with interactive query
python run_all.py
```

The script will ask for your query. Examples:
- "Show the trend of monthly online orders"
- "Predict monthly income for next year"
- "Compare spending between genders"
- "Give an overview of customer income"

---

*Last Updated: Project Phase 5 Documentation*
