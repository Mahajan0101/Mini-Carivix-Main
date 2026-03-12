"""
Intent Classifier for the Intelligent Query Processing System
Uses NLP to detect user intent from natural language queries
"""

import re
import pickle
import numpy as np
from collections import Counter

# Import training data
from src.intent_training_data import INTENT_TRAINING_DATA, INTENT_LABELS


# Consistent alphabetical intent labels
INTENT_LABELS = ["Compare", "Greeting", "Predict", "Summarise", "Trend"]


class IntentClassifier:
    """NLP-based intent classifier using TF-IDF and machine learning"""
    
    def __init__(self, model=None, vectorizer=None):
        self.model = model
        self.vectorizer = vectorizer
        self.intent_labels = INTENT_LABELS
    
    def preprocess_text(self, text):
        """Preprocess text for classification"""
        # Convert to lowercase
        text = text.lower()
        # Remove special characters but keep spaces
        text = re.sub(r'[^a-zA-Z0-9\s]', ' ', text)
        # Remove extra whitespace
        text = ' '.join(text.split())
        return text
    
    def train(self, training_data, labels):
        """
        Train the intent classifier
        
        Args:
            training_data: List of query strings
            labels: List of intent labels
        """
        from sklearn.feature_extraction.text import TfidfVectorizer
        from sklearn.linear_model import LogisticRegression
        from sklearn.pipeline import Pipeline
        
        # Create TF-IDF vectorizer
        self.vectorizer = TfidfVectorizer(
            ngram_range=(1, 2),
            max_features=1000,
            stop_words='english'
        )
        
        # Create and train the model
        self.model = Pipeline([
            ('tfidf', self.vectorizer),
            ('clf', LogisticRegression(max_iter=1000, random_state=42))
        ])
        
        # Fit the model
        self.model.fit(training_data, labels)
        
        return self
    
    def predict(self, query):
        """
        Predict the intent of a query
        
        Args:
            query: User query string
        
        Returns:
            Predicted intent label and confidence scores
        """
        if self.model is None or self.vectorizer is None:
            return "Summarise", {}
        
        # Preprocess the query
        processed_query = self.preprocess_text(query)
        
        # Predict
        prediction = self.model.predict([processed_query])[0]
        
        # Get probability scores and map to classes correctly
        probas = self.model.predict_proba([processed_query])[0]
        # Use the model's actual classes to ensure correct mapping
        confidence = dict(zip(self.model.classes_, probas))
        
        return prediction, confidence
    
    def predict_intent(self, query):
        """Convenience method to just get the intent"""
        intent, _ = self.predict(query)
        return intent
    
    def save(self, filepath):
        """Save the model to a pickle file"""
        with open(filepath, 'wb') as f:
            pickle.dump({
                'model': self.model,
                'vectorizer': self.vectorizer,
                'intent_labels': self.intent_labels
            }, f)
    
    @classmethod
    def load(cls, filepath):
        """Load a trained model from a pickle file"""
        with open(filepath, 'rb') as f:
            data = pickle.load(f)
        
        return cls(model=data['model'], vectorizer=data['vectorizer'])


class KeywordBasedClassifier:
    """Fallback keyword-based intent classifier"""
    
    # Keywords for each intent - balanced to reduce Summarise from catching everything
    INTENT_KEYWORDS = {
        "Trend": [
            # Core trend words
            "trend", "trends", "trending", "over time", "changing", "pattern",
            "patterns", "progression", "evolution", "historically", "historical",
            "time series", "trajectory", "movement", "shifting", "fluctuation",
            # Growth/decline words
            "increase", "increases", "increasing", "decrease", "decreases", "decreasing",
            "growth", "decline", "declining", "rising", "falling", "dropping",
            # Time-related
            "over the years", "over months", "year by year", "month by month",
            "from start to end", "period", "timeline"
        ],
        "Predict": [
            # Core prediction words
            "predict", "prediction", "predictions", "predicting",
            "forecast", "forecasting", "forecasts",
            "future", "upcoming", "next month", "next year", "next week",
            # Expectation words
            "will be", "will happen", "expect", "expecting", "expected",
            "estimate", "estimated", "estimates", "estimating",
            "project", "projected", "projection",
            "anticipate", "anticipated", "anticipation",
            "foresee", "foreseen", "outlook", "outlook for"
        ],
        "Compare": [
            # Core comparison words
            "compare", "comparison", "comparing", "comparisons",
            "vs", "versus", "vs.",
            "difference", "differences", "different", "differ",
            "between", "among", "amongst",
            "contrast", "contrasting", "versus",
            # Comparative words
            "more than", "less than", "higher", "lower", "greater", "fewer",
            "better", "worse", "larger", "smaller",
            "against", "as opposed to", "instead of"
        ],
        "Summarise": [
            # Only the most specific summary words (reduced from original)
            "summarize", "summarise", "summary", "summarizing",
            "overview", "overall picture", "big picture",
            "profile", "describe", "describe the",
            "statistics", "stats", "statistical",
            "key insights", "main findings", "highlights"
        ],
        "Greeting": [
            "how are you", "who are you", "what can you do"
        ]
    }
    
    def __init__(self):
        self.intent_keywords = self.INTENT_KEYWORDS
        self.intent_labels = list(self.intent_keywords.keys())
    
    def predict(self, query):
        """
        Predict intent using keyword matching
        
        Args:
            query: User query string
        
        Returns:
            Predicted intent and confidence scores
        """
        query_lower = query.lower()
        
        # Count keyword matches for each intent
        scores = {}
        for intent, keywords in self.intent_keywords.items():
            count = sum(1 for kw in keywords if kw in query_lower)
            scores[intent] = count
        
        # Normalize scores
        total = sum(scores.values())
        if total > 0:
            confidence = {k: v / total for k, v in scores.items()}
        else:
            # Default to Summarise if no keywords matched
            confidence = {k: 0.25 for k in self.intent_labels}
        
        # Get the intent with highest score
        if max(scores.values()) > 0:
            intent = max(scores, key=scores.get)
        else:
            intent = "Summarise"  # Default intent
        
        return intent, confidence
    
    def predict_intent(self, query):
        """Convenience method to just get the intent"""
        intent, _ = self.predict(query)
        return intent


class HybridIntentClassifier:
    """Hybrid classifier that combines ML model with keyword fallback"""
    
    def __init__(self, ml_classifier=None, keyword_classifier=None):
        self.ml_classifier = ml_classifier
        self.keyword_classifier = keyword_classifier or KeywordBasedClassifier()
        self.is_trained = ml_classifier is not None
    
    def train(self, training_data):
        """
        Train the ML-based classifier
        
        Args:
            training_data: List of dictionaries with 'query' and 'intent' keys
        """
        queries = [item['query'] for item in training_data]
        labels = [item['intent'] for item in training_data]
        
        self.ml_classifier = IntentClassifier()
        self.ml_classifier.train(queries, labels)
        self.is_trained = True
        
        return self
    
    def predict(self, query):
        """
        Predict intent with fallback
        
        Args:
            query: User query string
        
        Returns:
            Predicted intent and confidence scores
        """
        # 1. Exact Greeting Match (Aggressive Bypass)
        # We only catch very short queries that are explicitly just a greeting word.
        clean_query = query.strip().lower()
        greeting_words = {"hi", "hello", "hey", "greetings", "good morning", "good afternoon", "good evening"}
        simple_check = clean_query.rstrip("!?.")
        
        # Determine if it's a simple greeting
        is_simple_greeting = (
            simple_check in greeting_words and 
            len(clean_query) <= 10 and 
            len(clean_query.split()) <= 2
        )
        
        if is_simple_greeting:
            confidence = {k: 0.0 for k in self.keyword_classifier.intent_labels}
            confidence["Greeting"] = 1.0
            return "Greeting", confidence

        # 2. Detect analytical keywords to prevent misidentification as Greeting
        analytical_keywords = {
            "trend", "predict", "forecast", "compare", "summarise", "summarize", 
            "overview", "stats", "statistics", "income", "orders", "spend", 
            "loyalty", "visit", "monthly", "year", "next", "vs", "versus",
            "performance", "analysis", "data", "metric", "report"
        }
        has_analytical_terms = (
            any(kw in clean_query for kw in analytical_keywords) or 
            any(term in clean_query for term in ["over time", "show the", "distribution"]) or
            len(clean_query) > 20
        )

        # 3. Predict using ML and Keywords
        if self.is_trained and self.ml_classifier:
            ml_intent, ml_confidence = self.ml_classifier.predict(query)
            kw_intent, kw_confidence = self.keyword_classifier.predict(query)
            
            # Combine confidences (0.8 ML, 0.2 Keywords)
            ml_weight = 0.8
            kw_weight = 0.2
            combined_confidence = {}
            
            for intent in self.keyword_classifier.intent_labels:
                score = (
                    ml_weight * ml_confidence.get(intent, 0) +
                    kw_weight * kw_confidence.get(intent, 0)
                )
                combined_confidence[intent] = score
            
            # Apply Analytical Overrides: If analytical terms are found or query is long, kill Greeting
            if has_analytical_terms:
                combined_confidence["Greeting"] = 0.0
                # Boost Trend if "trend" is in query
                if "trend" in clean_query:
                    combined_confidence["Trend"] = combined_confidence.get("Trend", 0) + 1.0
            
            # Get the intent with highest final score
            best_intent = max(combined_confidence, key=combined_confidence.get)
            return best_intent, combined_confidence
        
        # Fallback to keyword-based
        return self.keyword_classifier.predict(query)
    
    def predict_intent(self, query):
        """Convenience method"""
        intent, _ = self.predict(query)
        return intent
    
    def save(self, filepath):
        """Save the classifier"""
        data = {
            'ml_classifier': self.ml_classifier,
            'keyword_classifier': self.keyword_classifier,
            'is_trained': self.is_trained
        }
        with open(filepath, 'wb') as f:
            pickle.dump(data, f)
    
    @classmethod
    def load(cls, filepath):
        """Load a trained classifier"""
        with open(filepath, 'rb') as f:
            data = pickle.load(f)
        
        return cls(
            ml_classifier=data['ml_classifier'],
            keyword_classifier=data.get('keyword_classifier')
        )


def train_intent_classifier():
    """Train and return an intent classifier"""
    classifier = HybridIntentClassifier()
    classifier.train(INTENT_TRAINING_DATA)
    return classifier


if __name__ == "__main__":
    # Test the intent classifier
    print("Training Intent Classifier...")
    classifier = train_intent_classifier()
    
    test_queries = [
        "Show the trend of monthly online orders",
        "Predict monthly income for next year",
        "Compare online vs store spending",
        "Summarize customer demographics",
        "What is the trend for brand loyalty?",
        "Can you forecast future spending?",
        "Show the difference between genders",
        "Give me an overview of shopping preferences"
    ]
    
    print("\nTesting Intent Classification:")
    print("-" * 60)
    
    for query in test_queries:
        intent, confidence = classifier.predict(query)
        print(f"\nQuery: {query}")
        print(f"Detected Intent: {intent}")
        print(f"Confidence: {confidence}")

