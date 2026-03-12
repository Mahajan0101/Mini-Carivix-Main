"""
Main Entry Point for the Intelligent Query Processing System
===============================================================
This is the main file that orchestrates the entire system:
1. Model training with improved accuracy
2. Query processing through NLP pipeline
3. Automatic visualization generation
4. Summary and JSON output generation

Usage:
    python main.py                    # Run full pipeline with example query
    python main.py --train            # Train the model only
    python main.py --query "..."      # Process a specific query
    python main.py --interactive      # Run in interactive mode
"""

import os
import sys
import json
import argparse

# Get the correct paths
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SCRIPT_DIR)


def get_script_directory():
    """Get the directory where this script is located"""
    return os.path.dirname(os.path.abspath(__file__))


def check_folders():
    """Ensure required folders exist"""
    os.makedirs("models", exist_ok=True)
    os.makedirs("reports", exist_ok=True)
    os.makedirs("outputs", exist_ok=True)


def load_model_metrics():
    """Load model metrics from JSON"""
    script_dir = get_script_directory()
    metrics_path = os.path.join(script_dir, "reports", "model_metrics.json")

    if os.path.exists(metrics_path):
        with open(metrics_path, "r") as f:
            return json.load(f)

    return None


def display_model_accuracy():
    """Display model accuracy and details"""
    print("\n" + "=" * 60)
    print("TRAINED MODEL ACCURACY REPORT")
    print("=" * 60)

    metrics = load_model_metrics()

    if metrics:
        accuracy = metrics.get("accuracy", 0)
        model_name = metrics.get("model_name", "N/A")

        print(f"\nModel Type: {model_name}")
        print(f"Model Accuracy: {accuracy * 100:.2f}%")

        if "classification_report" in metrics:
            print("\nClassification Report:")

            report = metrics["classification_report"]

            for label, scores in report.items():
                if isinstance(scores, dict):
                    precision = scores.get("precision", 0)
                    recall = scores.get("recall", 0)
                    f1 = scores.get("f1-score", 0)

                    print(
                        f"{label}: Precision={precision:.2f}, Recall={recall:.2f}, F1={f1:.2f}"
                    )
        
        if "class_distribution" in metrics:
            print("\nClass Distribution:")
            for cls, count in metrics["class_distribution"].items():
                print(f"  {cls}: {count}")

    else:
        print("Model metrics not found. Train the model first.")

    print("\n" + "-" * 60)
    print("SYSTEM CAPABILITIES")
    print("-" * 60)
    
    print("\nSupported Intents:")
    print("  • Trend - Analyze trends and patterns over time")
    print("  • Predict - Predict future values and forecast")
    print("  • Compare - Compare categories and groups")
    print("  • Summarise - Generate summaries and overviews")
    print("  • Greeting - Simple greetings and introductions")

    print("\nEntities:")
    print("  • Dataset columns (monthly_income, age, etc.)")
    print("  • Date fields")
    print("  • Category values (gender, city_tier, etc.)")

    print("\nVisualization Types:")
    print("  Bar Chart, Line Chart, Pie Chart, Scatter Plot")
    print("  Histogram, Box Plot, Area Chart, Heatmap")
    print("  Donut Chart, Stacked Bar, Radar Chart")

    print("\nQuery Capabilities:")
    print("  • Natural language query understanding")
    print("  • Intent classification with confidence scores")
    print("  • Entity extraction from queries")
    print("  • Automatic visualization selection")
    print("  • Summary generation")
    print("  • JSON output generation")

    print("\n" + "=" * 60)


def run_training():
    """Run training script"""
    print("\n" + "=" * 60)
    print("STARTING MODEL TRAINING")
    print("=" * 60)
    
    script_dir = get_script_directory()
    train_script = os.path.join(script_dir, "src", "train_model.py")
    
    # Run training
    os.system(f"python \"{train_script}\"")
    
    print("\nTraining completed!")


def run_unified_pipeline(query=None, interactive=False):
    """Run the unified pipeline"""
    print("\n" + "=" * 60)
    print("RUNNING UNIFIED PIPELINE")
    print("=" * 60)
    
    script_dir = get_script_directory()
    pipeline_script = os.path.join(script_dir, "src", "unified_pipeline.py")
    
    if interactive:
        os.system(f"python \"{pipeline_script}\" --interactive")
    elif query:
        os.system(f"python \"{pipeline_script}\" --query \"{query}\"")
    else:
        os.system(f"python \"{pipeline_script}\"")


def run_query_from_main(query):
    """Process a query directly from main without subprocess"""
    # Import here to avoid issues
    from src.unified_pipeline import UnifiedPipeline
    
    print("\n" + "=" * 60)
    print("INTELLIGENT QUERY PROCESSING")
    print("=" * 60)
    
    # Initialize pipeline
    pipeline = UnifiedPipeline()
    
    # Process query
    result = pipeline.process_query(query)
    
    # Display results
    pipeline._display_results(result)
    
    return result


def main():
    """Main entry point"""
    
    # Parse command line arguments
    parser = argparse.ArgumentParser(
        description='Intelligent Query Processing System',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py                          Run with example query
  python main.py --train                  Train the model only
  python main.py --query "your query"     Process a specific query
  python main.py --interactive            Run in interactive mode
  python main.py --example                Show example queries
        """
    )
    
    parser.add_argument('--train', action='store_true', 
                       help='Train the model with improved accuracy')
    parser.add_argument('--query', '-q', type=str, 
                       help='Process a specific query')
    parser.add_argument('--interactive', '-i', action='store_true', 
                       help='Run in interactive mode')
    parser.add_argument('--example', '-e', action='store_true', 
                       help='Show example queries')
    parser.add_argument('--accuracy', '-a', action='store_true', 
                       help='Show model accuracy report')
    
    args = parser.parse_args()
    
    # Print welcome message
    print("\n" + "=" * 60)
    print("CARIVIX INTELLIGENT QUERY PROCESSING SYSTEM")
    print("=" * 60)
    
    # Check/create folders
    check_folders()
    
    # Handle different modes
    if args.train:
        # Train model only
        run_training()
        display_model_accuracy()
        
    elif args.accuracy:
        # Show accuracy only
        display_model_accuracy()
        
    elif args.interactive:
        # Interactive mode
        print("\nStarting Interactive Mode...")
        run_unified_pipeline(interactive=True)
        
    elif args.query:
        # Process specific query
        run_query_from_main(args.query)
        
    elif args.example:
        # Show examples
        print("\n" + "=" * 60)
        print("EXAMPLE QUERIES")
        print("=" * 60)
        examples = [
            ("Trend Analysis", "Show the trend of monthly online orders"),
            ("Prediction", "Predict monthly income for next year"),
            ("Comparison", "Compare online vs store spending by gender"),
            ("Summary", "Summarize customer demographics"),
            ("Statistics", "What is the average income by city tier?"),
            ("Explicit Viz", "Show monthly online orders using a line chart"),
            ("Detailed Compare", "Compare discount sensitivity between age groups"),
            ("Overview", "Give me an overview of spending patterns")
        ]
        
        for i, (desc, query) in enumerate(examples, 1):
            print(f"\n{i}. {desc}:")
            print(f"   \"{query}\"")
        
        print("\n" + "=" * 60)
        print("To run a query: python main.py --query \"your query here\"")
        print("=" * 60)
        
    else:
        # Default: Show accuracy and run example query
        display_model_accuracy()
        
        print("\n" + "=" * 60)
        print("RUNNING EXAMPLE QUERY")
        print("=" * 60)
        
        # Run example query
        example_query = "Show the trend of monthly online orders"
        print(f"\nQuery: {example_query}\n")
        
        run_query_from_main(example_query)
        
        print("\n" + "=" * 60)
        print("PIPELINE COMPLETED SUCCESSFULLY")
        print("=" * 60)
        print("\nTo run your own queries:")
        print("  python main.py --query \"your query here\"")
        print("  python main.py --interactive")
        print("\nTo train the model:")
        print("  python main.py --train")
        print("=" * 60)


if __name__ == "__main__":
    main()

