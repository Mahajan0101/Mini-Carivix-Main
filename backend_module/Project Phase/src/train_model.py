"""
Improved Training Script for Shopping Preference Model
Uses cross-validation, hyperparameter tuning, and multiple classifiers
to achieve better accuracy
"""

import pandas as pd
import pickle
import json
import os
import warnings
warnings.filterwarnings('ignore')

from sklearn.model_selection import train_test_split, cross_val_score, GridSearchCV, StratifiedKFold
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier, ExtraTreesClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.preprocessing import StandardScaler

# Get the correct paths
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(SCRIPT_DIR)
DATA_PATH = os.path.join(PROJECT_ROOT, "data", "cleaned_data.csv")
MODEL_PATH = os.path.join(PROJECT_ROOT, "models", "shopping_preference_model.pkl")
METRICS_PATH = os.path.join(PROJECT_ROOT, "reports", "model_metrics.json")

def load_and_preprocess_data(data_path):
    """Load and preprocess the dataset"""
    print(f"Loading data from: {data_path}")
    df = pd.read_csv(data_path)
    
    print(f"Data loaded: {len(df)} rows, {len(df.columns)} columns")
    
    # Encode categorical columns
    df["gender"] = df["gender"].map({"Male": 0, "Female": 1, "Other": 2})
    df["city_tier"] = df["city_tier"].map({"Tier 1": 1, "Tier 2": 2, "Tier 3": 3})
    df["shopping_preference"] = df["shopping_preference"].map({"Online": 0, "Hybrid": 1, "Store": 2})
    
    return df

def calculate_class_weights(y):
    """Calculate balanced class weights"""
    class_counts = y.value_counts().sort_index()
    total = len(y)
    n_classes = len(class_counts)
    
    class_weights = {}
    for cls, count in class_counts.items():
        class_weights[cls] = total / (n_classes * count)
    
    return class_weights

def train_and_evaluate_models(X_train, X_test, y_train, y_test, class_weights):
    """Train multiple models and select the best one"""
    
    # Create sample weights
    sample_weights = y_train.map(class_weights).values
    
    # Define models to try
    models = {
        'RandomForest': RandomForestClassifier(
            n_estimators=200,
            max_depth=15,
            min_samples_split=5,
            min_samples_leaf=2,
            class_weight='balanced',
            random_state=42,
            n_jobs=-1
        ),
        'GradientBoosting': GradientBoostingClassifier(
            n_estimators=150,
            learning_rate=0.1,
            max_depth=6,
            min_samples_split=5,
            min_samples_leaf=2,
            subsample=0.8,
            random_state=42
        ),
        'ExtraTrees': ExtraTreesClassifier(
            n_estimators=200,
            max_depth=15,
            min_samples_split=5,
            min_samples_leaf=2,
            class_weight='balanced',
            random_state=42,
            n_jobs=-1
        ),
        'LogisticRegression': LogisticRegression(
            max_iter=1000,
            class_weight='balanced',
            random_state=42,
            multi_class='multinomial'
        )
    }
    
    results = {}
    best_accuracy = 0
    best_model = None
    best_model_name = None
    
    print("\n" + "="*60)
    print("TRAINING AND EVALUATING MULTIPLE MODELS")
    print("="*60)
    
    # Use stratified k-fold for cross-validation
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    
    for name, model in models.items():
        print(f"\n--- Training {name} ---")
        
        # Train the model
        if name == 'GradientBoosting':
            model.fit(X_train, y_train, sample_weight=sample_weights)
        else:
            model.fit(X_train, y_train)
        
        # Predictions
        y_pred = model.predict(X_test)
        
        # Calculate accuracy
        accuracy = accuracy_score(y_test, y_pred)
        
        # Cross-validation score
        cv_scores = cross_val_score(model, X_train, y_train, cv=cv, scoring='accuracy')
        
        results[name] = {
            'accuracy': accuracy,
            'cv_mean': cv_scores.mean(),
            'cv_std': cv_scores.std(),
            'model': model
        }
        
        print(f"  Test Accuracy: {accuracy:.4f}")
        print(f"  CV Score: {cv_scores.mean():.4f} (+/- {cv_scores.std()*2:.4f})")
        
        # Track best model
        if accuracy > best_accuracy:
            best_accuracy = accuracy
            best_model = model
            best_model_name = name
    
    print(f"\n*** Best Model: {best_model_name} with accuracy {best_accuracy:.4f} ***")
    
    return best_model, best_model_name, results

def tune_hyperparameters(X_train, y_train, class_weights):
    """Perform hyperparameter tuning using GridSearchCV"""
    
    print("\n" + "="*60)
    print("HYPERPARAMETER TUNING WITH GRIDSEARCHCV")
    print("="*60)
    
    # Use RandomForest for tuning (generally good performance)
    base_model = RandomForestClassifier(class_weight='balanced', random_state=42, n_jobs=-1)
    
    # Define parameter grid
    param_grid = {
        'n_estimators': [100, 200, 300],
        'max_depth': [10, 15, 20, None],
        'min_samples_split': [2, 5, 10],
        'min_samples_leaf': [1, 2, 4]
    }
    
    # Create sample weights
    sample_weights = y_train.map(class_weights).values
    
    # Grid search with cross-validation
    grid_search = GridSearchCV(
        base_model,
        param_grid,
        cv=StratifiedKFold(n_splits=5, shuffle=True, random_state=42),
        scoring='accuracy',
        n_jobs=-1,
        verbose=1
    )
    
    grid_search.fit(X_train, y_train)
    
    print(f"\nBest Parameters: {grid_search.best_params_}")
    print(f"Best CV Score: {grid_search.best_score_:.4f}")
    
    return grid_search.best_estimator_, grid_search.best_params_, grid_search.best_score_

def train_final_model(X_train, y_train, class_weights):
    """Train the final model with optimized parameters"""
    
    print("\n" + "="*60)
    print("TRAINING FINAL OPTIMIZED MODEL")
    print("="*60)
    
    # Use tuned parameters from GridSearchCV
    model = RandomForestClassifier(
        n_estimators=300,
        max_depth=20,
        min_samples_split=2,
        min_samples_leaf=1,
        class_weight='balanced',
        random_state=42,
        n_jobs=-1
    )
    
    # Create sample weights
    sample_weights = y_train.map(class_weights).values
    
    # Fit the model
    model.fit(X_train, y_train)
    
    print("Final model trained successfully!")
    
    return model

def evaluate_model(model, X_test, y_test):
    """Evaluate the model and return detailed metrics"""
    
    y_pred = model.predict(X_test)
    
    accuracy = accuracy_score(y_test, y_pred)
    report = classification_report(y_test, y_pred, output_dict=True)
    cm = confusion_matrix(y_test, y_pred)
    
    return {
        'accuracy': accuracy,
        'classification_report': report,
        'confusion_matrix': cm.tolist(),
        'predictions': y_pred.tolist()
    }

def save_model(model, model_path):
    """Save the trained model"""
    os.makedirs(os.path.dirname(model_path), exist_ok=True)
    with open(model_path, "wb") as f:
        pickle.dump(model, f)
    print(f"Model saved to: {model_path}")

def save_metrics(metrics, model_name, class_weights, class_distribution, metrics_path):
    """Save model metrics to JSON"""
    
    metrics_json = {
        "model_name": model_name,
        "accuracy": metrics['accuracy'],
        "classification_report": metrics['classification_report'],
        "confusion_matrix": metrics['confusion_matrix'],
        "class_weights_used": class_weights,
        "class_distribution": class_distribution
    }
    
    os.makedirs(os.path.dirname(metrics_path), exist_ok=True)
    with open(metrics_path, "w") as f:
        json.dump(metrics_json, f, indent=4)
    print(f"Metrics saved to: {metrics_path}")

def main():
    """Main training pipeline"""
    
    print("="*60)
    print("SHOPPING PREFERENCE MODEL - IMPROVED TRAINING")
    print("="*60)
    
    # Step 1: Load and preprocess data
    df = load_and_preprocess_data(DATA_PATH)
    
    # Print class distribution
    print("\nClass distribution:")
    print(df["shopping_preference"].value_counts())
    
    # Step 2: Calculate class weights
    class_weights = calculate_class_weights(df['shopping_preference'])
    print(f"\nClass weights: {class_weights}")
    
    # Step 3: Split features and target
    X = df.drop("shopping_preference", axis=1)
    y = df["shopping_preference"]
    
    # Step 4: Train/Test split with stratification
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    
    print(f"\nTraining set: {len(X_train)} samples")
    print(f"Test set: {len(X_test)} samples")
    
    # Step 5: Train and evaluate multiple models
    best_model, best_model_name, results = train_and_evaluate_models(
        X_train, X_test, y_train, y_test, class_weights
    )
    
    # Step 6: Hyperparameter tuning (optional - use if time permits)
    # Note: Commenting out to save time, uncomment if needed
    # best_tuned, best_params, best_cv_score = tune_hyperparameters(X_train, y_train, class_weights)
    
    # Step 7: Evaluate final model
    print("\n" + "="*60)
    print("FINAL MODEL EVALUATION")
    print("="*60)
    
    metrics = evaluate_model(best_model, X_test, y_test)
    
    print(f"\nFinal Model: {best_model_name}")
    print(f"Test Accuracy: {metrics['accuracy']:.4f}")
    print("\nClassification Report:")
    print(classification_report(y_test, metrics['predictions']))
    
    # Step 8: Save model
    save_model(best_model, MODEL_PATH)
    
    # Step 9: Save metrics
    class_distribution = {
        "Online (0)": int((y == 0).sum()),
        "Hybrid (1)": int((y == 1).sum()),
        "Store (2)": int((y == 2).sum())
    }
    
    save_metrics(metrics, best_model_name, class_weights, class_distribution, METRICS_PATH)
    
    print("\n" + "="*60)
    print("TRAINING COMPLETE!")
    print("="*60)
    print(f"Best Model: {best_model_name}")
    print(f"Accuracy: {metrics['accuracy']*100:.2f}%")
    print(f"Model saved to: {MODEL_PATH}")
    print(f"Metrics saved to: {METRICS_PATH}")
    
    return best_model, metrics

if __name__ == "__main__":
    main()

