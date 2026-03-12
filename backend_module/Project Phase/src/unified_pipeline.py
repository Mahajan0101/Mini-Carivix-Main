"""
Unified Pipeline for Intelligent Query Processing
=====================================================
This module provides a complete pipeline that:
1. Takes user query as input
2. Processes the query through NLP (intent detection + entity extraction)
3. Automatically generates visualization
4. Generates summary
5. Generates JSON output
6. Saves all outputs to files

Author: AI Assistant
"""

import os
import sys
import json
import pickle
import pandas as pd
import numpy as np
from datetime import datetime

# Import all NLP components - use src module for intent/entity
from src.intent_classifier import HybridIntentClassifier, train_intent_classifier
from src.entity_extractor import EntityExtractor
from src.visualization_engine import VisualizationEngine, detect_visualization_from_query
from src.summary_generator import SummaryGenerator

# Import visualization from the new visualization module
from visualization.visualization_generator import VisualizationGenerator

# Import greet module
from src.greet_module import GreetModule

# Get the correct paths
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(SCRIPT_DIR)
DATA_PATH = os.path.join(PROJECT_ROOT, "data", "cleaned_data.csv")
MODEL_PATH = os.path.join(PROJECT_ROOT, "models", "shopping_preference_model.pkl")
SYSTEM_PATH = os.path.join(PROJECT_ROOT, "models", "intelligent_query_system.pkl")
OUTPUT_DIR = os.path.join(PROJECT_ROOT, "outputs")


class UnifiedPipeline:
    """
    Complete pipeline for processing user queries and generating all outputs
    """
    
    def __init__(self, data_path=None, retrain_model=False):
        """
        Initialize the unified pipeline
        
        Args:
            data_path: Path to the dataset (optional)
            retrain_model: Whether to retrain the model
        """
        self.data_path = data_path or DATA_PATH
        self.output_dir = OUTPUT_DIR
        
        # Initialize components
        self.intent_classifier = None
        self.entity_extractor = EntityExtractor()
        self.visualization_engine = VisualizationEngine()
        self.summary_generator = SummaryGenerator()
        self.viz_generator = VisualizationGenerator()
        self.greet_module = GreetModule() # Added
        
        # Data
        self.data = None
        self.model = None
        self.model_metrics = None
        
        # Create output directory
        os.makedirs(self.output_dir, exist_ok=True)
        
        # Initialize everything
        self._initialize(retrain_model)
    
    def _initialize(self, retrain_model=False):
        """Initialize all components"""
        print("\n" + "="*60)
        print("INITIALIZING UNIFIED PIPELINE")
        print("="*60)
        
        # Load data
        self._load_data()
        
        # Train or load intent classifier
        self._setup_intent_classifier()
        
        # Load shopping preference model
        self._load_shopping_model()
        
        # Load model metrics
        self._load_model_metrics()
        
        print("\n✓ Pipeline initialized successfully!")
    
    def _load_data(self):
        """Load the dataset"""
        try:
            if os.path.exists(self.data_path):
                self.data = pd.read_csv(self.data_path)
                print(f"✓ Data loaded: {len(self.data)} records, {len(self.data.columns)} columns")
            else:
                print(f"⚠ Data file not found at: {self.data_path}")
                print("  Creating sample data for demonstration...")
                self._create_sample_data()
        except Exception as e:
            print(f"⚠ Error loading data: {e}")
            self._create_sample_data()
    
    def _create_sample_data(self):
        """Create sample data if no data file exists"""
        np.random.seed(42)
        n_samples = 500
        
        self.data = pd.DataFrame({
            'age': np.random.randint(18, 65, n_samples),
            'monthly_income': np.random.randint(10000, 200000, n_samples),
            'daily_internet_hours': np.random.uniform(1, 12, n_samples),
            'smartphone_usage_years': np.random.randint(1, 20, n_samples),
            'social_media_hours': np.random.uniform(0, 8, n_samples),
            'online_payment_trust_score': np.random.randint(1, 10, n_samples),
            'tech_savvy_score': np.random.randint(1, 10, n_samples),
            'monthly_online_orders': np.random.randint(0, 20, n_samples),
            'monthly_store_visits': np.random.randint(0, 15, n_samples),
            'avg_online_spend': np.random.uniform(100, 50000, n_samples),
            'avg_store_spend': np.random.uniform(100, 80000, n_samples),
            'discount_sensitivity': np.random.randint(1, 10, n_samples),
            'return_frequency': np.random.randint(0, 10, n_samples),
            'avg_delivery_days': np.random.randint(1, 7, n_samples),
            'delivery_fee_sensitivity': np.random.randint(1, 10, n_samples),
            'free_return_importance': np.random.randint(1, 10, n_samples),
            'product_availability_online': np.random.randint(1, 10, n_samples),
            'impulse_buying_score': np.random.randint(1, 10, n_samples),
            'need_touch_feel_score': np.random.randint(1, 10, n_samples),
            'brand_loyalty_score': np.random.randint(1, 10, n_samples),
            'environmental_awareness': np.random.randint(1, 10, n_samples),
            'time_pressure_level': np.random.randint(1, 10, n_samples),
            'gender': np.random.choice(['Male', 'Female', 'Other'], n_samples),
            'city_tier': np.random.choice(['Tier 1', 'Tier 2', 'Tier 3'], n_samples),
            'shopping_preference': np.random.choice(['Online', 'Hybrid', 'Store'], n_samples)
        })
        print(f"✓ Sample data created: {len(self.data)} records")
    
    def _setup_intent_classifier(self):
        """Setup and train the intent classifier"""
        try:
            # Try to load existing classifier
            if os.path.exists(SYSTEM_PATH):
                print("Loading existing intent classifier...")
                self.intent_classifier = HybridIntentClassifier.load(SYSTEM_PATH)
            else:
                print("Training new intent classifier...")
                from src.intent_training_data import INTENT_TRAINING_DATA
                self.intent_classifier = train_intent_classifier()
                self.intent_classifier.save(SYSTEM_PATH)
            print("✓ Intent classifier ready")
        except Exception as e:
            print(f"⚠ Error setting up intent classifier: {e}")
            from src.intent_classifier import KeywordBasedClassifier
            self.intent_classifier = KeywordBasedClassifier()
    
    def _load_shopping_model(self):
        """Load the shopping preference prediction model"""
        try:
            if os.path.exists(MODEL_PATH):
                with open(MODEL_PATH, 'rb') as f:
                    self.model = pickle.load(f)
                print("✓ Shopping preference model loaded")
            else:
                print("⚠ Shopping preference model not found. Run train_model.py first.")
        except Exception as e:
            print(f"⚠ Error loading model: {e}")
    
    def _load_model_metrics(self):
        """Load model metrics"""
        metrics_path = os.path.join(PROJECT_ROOT, "reports", "model_metrics.json")
        try:
            if os.path.exists(metrics_path):
                with open(metrics_path, 'r') as f:
                    self.model_metrics = json.load(f)
                print("✓ Model metrics loaded")
        except Exception as e:
            print(f"⚠ Error loading metrics: {e}")
    
    def process_query(self, query, generate_visualization=True, save_outputs=False):
        """
        Process a user query through the complete pipeline
        
        Args:
            query: User query string
            generate_visualization: Whether to generate visualization
            save_outputs: Whether to save outputs to files
        
        Returns:
            Dictionary containing all results
        """
        print("\n" + "="*60)
        print(f"PROCESSING QUERY: {query}")
        print("="*60)
        
        # Step 1: Detect Intent
        intent, intent_confidence = self._detect_intent(query)
        print(f"\n📌 Intent Detected: {intent}")
        print(f"   Confidence: {intent_confidence}")
        
        # Handle Greetings early
        if intent == "Greeting":
            greeting_text = self.greet_module.generate_response(query)
            return {
                'query': query,
                'intent': intent,
                'intent_confidence': intent_confidence,
                'entities': {},
                'visualization': None,
                'summary': greeting_text,
                'json_output': {"message": greeting_text},
                'image_base64': None,
                'visualization_file': None,
                'data_preview': None
            }

        # Step 2: Extract Entities
        entities = self.entity_extractor.extract_entities(query)
        print(f"\n📌 Entities Extracted: {entities.get('columns', [])}")
        
        # Step 3: Determine Visualization
        viz_result = self.visualization_engine.process(query, intent, entities)
        visualization = viz_result['final_visualization']
        print(f"\n📌 Visualization Selected: {visualization}")
        
        # Step 4: Prepare Data for Visualization
        viz_data = self._prepare_visualization_data(entities, intent)
        
        # Step 5: Generate Visualization
        viz_base64 = None
        viz_path = None
        if generate_visualization and viz_data is not None:
            viz_base64, viz_path = self._generate_visualization(visualization, viz_data, entities, save_to_disk=save_outputs)
        
        # Step 6: Generate Summary
        summary = self.summary_generator.generate_summary(
            intent, entities, visualization, viz_data
        )
        
        # Step 7: Generate JSON Output
        json_output = self.summary_generator.generate_json_output(
            intent, entities, visualization, viz_data, summary
        )
        
        # Add additional info to JSON output
        json_output['query'] = query
        json_output['timestamp'] = datetime.now().isoformat()
        json_output['visualization_file'] = viz_path
        if viz_base64:
            json_output['visualization_base64'] = viz_base64[:100] + "..." if len(viz_base64) > 100 else viz_base64
        
        # Step 8: Save Outputs
        if save_outputs:
            self._save_outputs(query, json_output, viz_path)
        
        # Compile results
        result = {
            'query': query,
            'intent': intent,
            'intent_confidence': intent_confidence,
            'entities': entities,
            'visualization': visualization,
            'summary': summary,
            'json_output': json_output,
            'image_base64': viz_base64,
            'visualization_file': viz_path,
            'data_preview': viz_data.head(5).to_dict() if viz_data is not None else None
        }
        
        return result

    
    def _detect_intent(self, query):
        """Detect intent from query"""
        if self.intent_classifier:
            return self.intent_classifier.predict(query)
        else:
            return "Summarise", {}
    
    def _prepare_visualization_data(self, entities, intent):
        """Prepare data for visualization"""
        if self.data is None:
            return None
        
        columns = entities.get("columns", [])
        
        if not columns:
            # Return full dataset for summarization
            return self.data.copy()
        
        # Filter to requested columns
        valid_columns = [c for c in columns if c in self.data.columns]
        
        if not valid_columns:
            return self.data.copy()
        
        # For comparison queries, include grouping columns
        if intent == "Compare":
            cat_columns = ["gender", "city_tier", "shopping_preference"]
            for cat in cat_columns:
                if cat not in valid_columns and cat in self.data.columns:
                    valid_columns.append(cat)
                    break
        
        return self.data[valid_columns].copy()
    
    def _generate_visualization(self, viz_type, data, entities, save_to_disk=False):
        """Generate visualization"""
        try:
            columns = entities.get("columns", [])
            if not columns and data is not None:
                columns = [data.columns[0]] if len(data.columns) > 0 else []
            
            fig = self.viz_generator.create_visualization(viz_type, data, columns, 
                                                          entities.get('columns', ['Analysis']))
            
            # 1. Get base64 FIRST (important: save_to_file closes the figure)
            base64_img = self.viz_generator.save_to_base64()
            
            # 2. Save to file ONLY if requested
            viz_path = None
            if save_to_disk:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                viz_filename = f"visualization_{timestamp}.png"
                viz_path = os.path.join(self.output_dir, viz_filename)
                self.viz_generator.save_to_file(viz_path)
            
            return base64_img, viz_path
        except Exception as e:
            print(f"⚠ Error generating visualization: {e}")
            return None, None

    
    def _save_outputs(self, query, json_output, viz_path):
        """Save all outputs to files"""
        try:
            # Save JSON output
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            query_hash = str(abs(hash(query)))[:8]
            
            # Save JSON
            json_filename = f"output_{query_hash}_{timestamp}.json"
            json_path = os.path.join(self.output_dir, json_filename)
            
            with open(json_path, 'w') as f:
                json.dump(json_output, f, indent=4, default=str)
            
            print(f"\n✓ JSON output saved: {json_path}")
            
            if viz_path:
                print(f"✓ Visualization saved: {viz_path}")
            
            return json_path, viz_path
        except Exception as e:
            print(f"⚠ Error saving outputs: {e}")
            return None, None
    
    def run_interactive_mode(self):
        """Run the pipeline in interactive mode"""
        print("\n" + "="*60)
        print("INTERACTIVE QUERY MODE")
        print("="*60)
        print("Type your queries below. Type 'exit' or 'quit' to end.")
        print("Type 'help' for example queries.")
        print("="*60)
        
        example_queries = [
            "Show the trend of monthly online orders",
            "Predict monthly income for next year",
            "Compare online vs store spending by gender",
            "Summarize customer demographics",
            "What is the average income by city tier?",
            "Show monthly online orders trend using a line chart",
            "Compare discount sensitivity between age groups"
        ]
        
        while True:
            print("\n" + "-"*40)
            query = input("Enter your query: ").strip()
            
            if query.lower() in ['exit', 'quit', 'q']:
                print("\nThank you for using the Intelligent Query System!")
                break
            
            if query.lower() == 'help':
                print("\nExample queries:")
                for i, ex in enumerate(example_queries, 1):
                    print(f"  {i}. {ex}")
                continue
            
            if not query:
                print("Please enter a valid query.")
                continue
            
            # Process the query
            result = self.process_query(query)
            
            # Display results
            self._display_results(result)
    
    def _display_results(self, result):
        """Display query results in a formatted way"""
        print("\n" + "="*60)
        print("QUERY RESULTS")
        print("="*60)
        
        print(f"\n📌 Intent: {result['intent']}")
        print(f"📌 Entities: {', '.join(result['entities'].get('columns', []))}")
        print(f"📌 Visualization: {result['visualization']}")
        
        print(f"\n📊 Summary:")
        print("-" * 40)
        print(result['summary'])
        
        if result['visualization_file']:
            print(f"\n📈 Visualization saved to: {result['visualization_file']}")
        
        print(f"\n📄 JSON output keys: {list(result['json_output'].keys())}")
        
        # Show model accuracy if available
        if self.model_metrics:
            print(f"\n🎯 Model Accuracy: {self.model_metrics.get('accuracy', 0)*100:.2f}%")
    
    def predict_shopping_preference(self, customer_data):
        """
        Predict shopping preference for a customer
        
        Args:
            customer_data: Dictionary with customer attributes
        
        Returns:
            Prediction result
        """
        if self.model is None:
            return {"error": "Model not loaded"}
        
        try:
            # Convert to DataFrame
            df_input = pd.DataFrame([customer_data])
            
            # Make prediction
            prediction = self.model.predict(df_input)[0]
            
            # Map prediction to label
            mapping = {0: "Online", 1: "Hybrid", 2: "Store"}
            result = mapping.get(prediction, "Unknown")
            
            return {
                "prediction": result,
                "customer_data": customer_data,
                "model_accuracy": self.model_metrics.get('accuracy', 0) if self.model_metrics else None
            }
        except Exception as e:
            return {"error": str(e)}


def run_pipeline(query=None, interactive=False):
    """
    Run the unified pipeline
    
    Args:
        query: Single query to process (optional)
        interactive: Whether to run in interactive mode
    
    Returns:
        Query result or None
    """
    # Initialize pipeline
    pipeline = UnifiedPipeline()
    
    if interactive:
        # Run interactive mode
        pipeline.run_interactive_mode()
        return None
    
    if query:
        # Process single query
        result = pipeline.process_query(query)
        pipeline._display_results(result)
        return result
    
    # No query provided, show help
    print("\nUnified Pipeline Ready!")
    print("Usage:")
    print("  - run_pipeline(query='your query')  # Process single query")
    print("  - run_pipeline(interactive=True)    # Run in interactive mode")
    print("\nExample queries:")
    example_queries = [
        "Show the trend of monthly online orders",
        "Predict monthly income for next year",
        "Compare online vs store spending by gender",
        "Summarize customer demographics"
    ]
    for q in example_queries:
        print(f"  - {q}")
    
    return None


if __name__ == "__main__":
    # Run in interactive mode by default
    print("\n" + "="*60)
    print("INTELLIGENT QUERY PROCESSING SYSTEM")
    print("="*60)
    
    import argparse
    
    parser = argparse.ArgumentParser(description='Unified Query Processing Pipeline')
    parser.add_argument('--query', '-q', type=str, help='Query to process')
    parser.add_argument('--interactive', '-i', action='store_true', help='Run in interactive mode')
    parser.add_argument('--train', '-t', action='store_true', help='Retrain models')
    
    args = parser.parse_args()
    
    # Initialize pipeline
    pipeline = UnifiedPipeline(retrain_model=args.train)
    
    if args.query:
        # Process single query
        result = pipeline.process_query(args.query)
        pipeline._display_results(result)
    elif args.interactive:
        # Interactive mode
        pipeline.run_interactive_mode()
    else:
        # Default: show example
        print("\nNo query provided. Running example query...")
        example_query = "Show the trend of monthly online orders"
        result = pipeline.process_query(example_query)
        pipeline._display_results(result)
        
        print("\n" + "="*60)
        print("To run your own query:")
        print("  python unified_pipeline.py --query 'your query here'")
        print("  python unified_pipeline.py --interactive")
        print("="*60)

