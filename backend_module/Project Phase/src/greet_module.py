"""
Greet Module - Handles greetings and introductory queries
"""

import random

class GreetModule:
    """
    Handles generating friendly responses for greetings and general inquiries
    """
    
    def __init__(self):
        self.greetings = [
            "Hello! I'm Mini Carivix, your intelligent business analyst. How can I help you unlock insights today? 📊",
            "Hi there! Ready to explore your data? I can help you find trends, make predictions, or compare metrics. What's our first query? 🚀",
            "Greetings! I've been crunching numbers and I'm ready for your questions. What would you like to analyze? 💡",
            "Hello! I'm here to help you turn data into decisions. Ask me about spending patterns, customer demographics, or future trends.",
            "Hi! I'm Mini Carivix. I can visualize your business metrics in real-time. What should we look at today? 📈"
        ]
        
        self.help_responses = [
            "I'm designed to help you analyze customer shopping patterns. You can try queries like:\n"
            "• 'Show the trend of monthly online orders'\n"
            "• 'Predict monthly income for next year'\n"
            "• 'Compare spending between genders'\n"
            "• 'Summarize customer demographics'\n\n"
            "I also support various visualizations like Bar Charts, Line Charts, and Pie Charts!",
            
            "I specialize in four key analysis types:\n"
            "1. **Trend Analysis**: Monitoring changes over time (e.g., 'What is the trend for brand loyalty?')\n"
            "2. **Predictions**: Forecasting future values (e.g., 'Forecast social media usage')\n"
            "3. **Comparisons**: Grouping data by categories (e.g., 'Compare income by city tier')\n"
            "4. **Summaries**: High-level statistical overviews (e.g., 'Summarize spending behavior')"
        ]
        
        self.identity_responses = [
            "I am Mini Carivix, a high-performance AI business analyst. I combine Machine Learning for predictions with Natural Language Processing to understand your business questions and generate instant visualizations.",
            "I'm your dedicated Business Intelligence assistant. I analyze dataset variables like income, spending, and digital habits to give you a competitive edge. 🌟"
        ]

    def generate_response(self, query):
        """
        Generate a greeting response based on the query
        """
        query_lower = query.lower()
        
        # Identity queries
        if any(word in query_lower for word in ["who are you", "your name", "what are you"]):
            return random.choice(self.identity_responses)
            
        # Help queries
        if any(word in query_lower for word in ["help", "what can you do", "commands", "options"]):
            return random.choice(self.help_responses)
            
        # Default greeting
        return random.choice(self.greetings)
