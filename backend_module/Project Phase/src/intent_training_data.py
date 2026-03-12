"""
Intent Training Data for the Intelligent Query Processing System
Contains labeled queries for 4 intents: Trend, Predict, Compare, Summarise
"""

# Trend Intent - Questions about changes over time, patterns, increases/decreases
TREND_QUERIES = [
    # Direct trend queries
    "Show the trend of monthly online orders",
    "What is the trend for monthly income?",
    "How has discount sensitivity changed?",
    "Show trend in tech savviness scores",
    "What is the trend for online spending?",
    "Display trend of brand loyalty over time",
    "Show the trend for smartphone usage years",
    "How is social media usage trending?",
    "What is the trend in store visits?",
    "Show trend for delivery fee sensitivity",
    "Trend analysis of impulse buying score",
    "How is environmental awareness trending?",
    "Show trend of time pressure level",
    "What is the trend for product availability online?",
    "Display trend in free return importance",
    "Trend of return frequency over time",
    "Show trend in payment trust score",
    "How are online orders trending?",
    "What is the trend pattern for age distribution?",
    "Show trend of city tier distribution",
    
    # Alternative phrasings
    "Analyze the trend of monthly online orders",
    "What does the trend show for monthly income?",
    "How has monthly store visits been changing?",
    "Show me the trend for avg online spend",
    "What is the pattern trend for brand loyalty?",
    "Display trend analysis for social media hours",
    "How is the spending trend for online purchases?",
    "Show trend line for tech savvy score",
    "What is the growth trend for smartphone users?",
    "Analyze trend in discount sensitivity"
]

# Predict Intent - Questions about future predictions, forecasting
PREDICT_QUERIES = [
    # Direct prediction queries
    "Predict monthly online orders for next month",
    "What will be the monthly income next year?",
    "Predict the tech savviness score for new customers",
    "Forecast online spending for next quarter",
    "Predict store visit frequency",
    "What is the predicted discount sensitivity?",
    "Predict brand loyalty score for customers",
    "Forecast social media usage hours",
    "Predict impulse buying tendency",
    "What will be the average delivery days?",
    "Predict environmental awareness level",
    "Forecast return frequency",
    "Predict time pressure for next month",
    "What is the predicted online payment trust?",
    "Predict free return importance",
    "Forecast monthly store spend",
    "Predict product availability needs",
    "What will be the touch feel importance?",
    "Predict monthly online orders next month",
    "Forecast spending patterns",
    
    # Alternative phrasings
    "What can we expect for monthly income next month?",
    "Predict what will happen to online orders",
    "What is the forecast for monthly store visits?",
    "Can you predict tech savviness for next quarter?",
    "What are the predicted spending amounts?",
    "Forecast the trend for brand loyalty",
    "What will online spending be next month?",
    "Predict customer behavior for next month",
    "What is the future outlook for store visits?",
    "Can you forecast social media usage patterns?"
]

# Compare Intent - Questions about comparing categories, groups, or variables
COMPARE_QUERIES = [
    # Direct comparison queries
    "Compare online vs store spending",
    "Compare monthly income across city tiers",
    "Compare shopping preferences by gender",
    "Compare discount sensitivity between age groups",
    "Compare online orders vs store visits",
    "Compare brand loyalty across demographics",
    "Compare tech savviness by city tier",
    "Compare spending patterns between genders",
    "Compare return frequency by shopping mode",
    "Compare delivery preferences across segments",
    "Compare environmental awareness by income level",
    "Compare impulse buying by age group",
    "Compare online payment trust across genders",
    "Compare touch feel importance by preference",
    "Compare time pressure across city tiers",
    "Compare free return importance by shopping preference",
    "Compare product availability expectations",
    "Compare smartphone usage across age groups",
    "Compare social media usage by income",
    "Compare spending between online and store",
    
    # Alternative phrasings
    "What is the difference between online and store spending?",
    "Show comparison of income across city tiers",
    "How does gender affect shopping preference?",
    "Compare the spending patterns of different age groups",
    "What are the differences in brand loyalty by gender?",
    "Analyze the differences between online and store customers",
    "Show me the comparison of tech savviness scores",
    "What is the difference in discount sensitivity by gender?",
    "Compare online orders with store visits",
    "How do returns differ by shopping preference?"
]

# Summarise Intent - Questions about overall summary, statistics, insights
SUMMARISE_QUERIES = [
    # Direct summary queries
    "Summarize the customer demographics",
    "Give me an overview of spending patterns",
    "Summarize the shopping behavior",
    "What is the overall tech savviness?",
    "Summarize online shopping trends",
    "Show summary of monthly income distribution",
    "What are the key insights about customers?",
    "Summarize the customer base",
    "Give me a summary of store performance",
    "Summarize the online shopping statistics",
    "What is the overall brand loyalty?",
    "Summarize delivery performance metrics",
    "Show overview of discount sensitivity",
    "What are the summary statistics for age?",
    "Summarize the return behavior",
    "Give overview of payment trust levels",
    "Summarize environmental awareness",
    "What is the overall touch feel requirement?",
    "Summarize the impulse buying patterns",
    "Give me a complete picture of shopping preferences",
    
    # Alternative phrasings
    "Provide an overview of customer characteristics",
    "What is the general spending behavior?",
    "Give me the key statistics about customers",
    "Summarize the main findings about shopping",
    "What do the customer statistics show?",
    "Provide insights into online shopping patterns",
    "What is the summary of customer behavior?",
    "Give me the overall picture of spending",
    "What are the main trends in customer data?",
    "Summarize the key metrics for customers"
]

# Greeting Intent - Simple greetings and introductions
GREET_QUERIES = [
    "Hi", "Hello", "Hey", "Good morning", "Good afternoon", "Good evening",
    "How are you?", "What's up?", "Hi there", "Hello there",
    "Greetings", "Hey assistant", "Hi Mini Carivix", "Hello assistant",
    "What can you do?", "Help me", "Who are you?"
]

# All training data with labels
INTENT_TRAINING_DATA = []

for query in TREND_QUERIES:
    INTENT_TRAINING_DATA.append({"query": query, "intent": "Trend"})

for query in PREDICT_QUERIES:
    INTENT_TRAINING_DATA.append({"query": query, "intent": "Predict"})

for query in COMPARE_QUERIES:
    INTENT_TRAINING_DATA.append({"query": query, "intent": "Compare"})

for query in SUMMARISE_QUERIES:
    INTENT_TRAINING_DATA.append({"query": query, "intent": "Summarise"})

for query in GREET_QUERIES:
    INTENT_TRAINING_DATA.append({"query": query, "intent": "Greeting"})

# Export for training
INTENT_LABELS = ["Compare", "Greeting", "Predict", "Summarise", "Trend"]

# Visualization keywords in queries
VISUALIZATION_KEYWORDS = {
    "bar chart": "Bar Chart",
    "bar": "Bar Chart",
    "line chart": "Line Chart",
    "line": "Line Chart",
    "pie chart": "Pie Chart",
    "pie": "Pie Chart",
    "scatter plot": "Scatter Plot",
    "scatter": "Scatter Plot",
    "histogram": "Histogram",
    "box plot": "Box Plot",
    "box": "Box Plot",
    "area chart": "Area Chart",
    "area": "Area Chart",
    "heatmap": "Heatmap",
    "stacked bar": "Stacked Bar Chart",
    "stacked bar chart": "Stacked Bar Chart",
    "donut chart": "Donut Chart",
    "donut": "Donut Chart",
    "bubble chart": "Bubble Chart",
    "bubble": "Bubble Chart",
    "tree map": "Tree Map",
    "treemap": "Tree Map",
    "funnel chart": "Funnel Chart",
    "funnel": "Funnel Chart",
    "radar chart": "Radar Chart",
    "radar": "Radar Chart",
    "waterfall chart": "Waterfall Chart",
    "waterfall": "Waterfall Chart"
}

