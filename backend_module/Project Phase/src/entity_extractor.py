"""
Entity Extraction Module for the Intelligent Query Processing System
Maps natural language terms to dataset columns
"""

import re

# Entity mapping: natural language terms to dataset columns
ENTITY_MAPPINGS = {
    # Age related
    "age": ["age", "customer age", "user age", "client age", "years old", "age group"],
    "age_group": ["age group", "age bracket", "age category"],
    
    # Income related
    "monthly_income": ["monthly income", "income", "salary", "earnings", "monthly salary", 
                       "pay", "monthly earnings", "annual income", "yearly income"],
    
    # Internet usage
    "daily_internet_hours": ["daily internet hours", "internet hours", "internet usage", 
                             "online time", "daily internet usage", "screen time"],
    
    # Smartphone
    "smartphone_usage_years": ["smartphone usage years", "smartphone years", "phone experience",
                               "years using smartphone", "smartphone experience"],
    
    # Social media
    "social_media_hours": ["social media hours", "social media", "social media usage",
                           "time on social media", "social networking"],
    
    # Payment trust
    "online_payment_trust_score": ["online payment trust", "payment trust", "payment confidence",
                                    "trust in online payments", "payment security"],
    
    # Tech savviness
    "tech_savvy_score": ["tech savvy", "tech savviness", "technology knowledge", 
                         "tech skills", "technical expertise", "technology savvy"],
    
    # Online orders
    "monthly_online_orders": ["monthly online orders", "online orders", "online purchases",
                              "monthly online purchases", "orders online", "internet orders"],
    
    # Store visits
    "monthly_store_visits": ["monthly store visits", "store visits", "in-store visits",
                             "physical store visits", "visits to store", "store trips"],
    
    # Online spend
    "avg_online_spend": ["avg online spend", "online spend", "online spending", 
                         "average online spend", "online purchase amount", "internet spending"],
    
    # Store spend
    "avg_store_spend": ["avg store spend", "store spend", "in-store spending",
                        "average store spend", "store purchase amount", "physical store spending"],
    
    # Discount sensitivity
    "discount_sensitivity": ["discount sensitivity", "discount preference", "discount seeking",
                              "sensitivity to discounts", "coupon usage", "deal seeking"],
    
    # Return frequency
    "return_frequency": ["return frequency", "returns", "product returns", 
                         "return behavior", "return rate"],
    
    # Delivery days
    "avg_delivery_days": ["avg delivery days", "delivery days", "delivery time",
                          "shipping time", "delivery speed", "days to deliver"],
    
    # Delivery fee sensitivity
    "delivery_fee_sensitivity": ["delivery fee sensitivity", "delivery fee", "shipping cost",
                                  "delivery charges", "shipping fee", "delivery price"],
    
    # Free return importance
    "free_return_importance": ["free return importance", "free returns", "return policy",
                               "free return", "no cost returns"],
    
    # Product availability
    "product_availability_online": ["product availability online", "product availability",
                                     "inventory online", "online stock", "availability"],
    
    # Impulse buying
    "impulse_buying_score": ["impulse buying", "impulse buying score", "impulse purchases",
                             "spontaneous buying", "unplanned purchases"],
    
    # Touch feel
    "need_touch_feel_score": ["need touch feel", "touch and feel", "in-store experience",
                              "physical inspection", "tactile preference"],
    
    # Brand loyalty
    "brand_loyalty_score": ["brand loyalty", "brand loyalty score", "brand commitment",
                            "loyalty to brands", "brand preference"],
    
    # Environmental awareness
    "environmental_awareness": ["environmental awareness", "environmental", "eco-friendly",
                                  "green", "sustainability", "eco consciousness"],
    
    # Time pressure
    "time_pressure_level": ["time pressure", "time pressure level", "time constraints",
                            "urgency", "busy", "time scarcity"],
    
    # Gender
    "gender": ["gender", "sex", "male", "female", "gender identity"],
    
    # City tier
    "city_tier": ["city tier", "city type", "location", "city", "tier", 
                  "tier 1", "tier 2", "tier 3", "metropolitan"],
    
    # Shopping preference
    "shopping_preference": ["shopping preference", "shopping mode", "shopping style",
                            "preferred shopping", "shopping method", "preference"]
}

# Reverse mapping for quick lookup (term -> column)
def build_reverse_mapping():
    reverse_map = {}
    for col, terms in ENTITY_MAPPINGS.items():
        for term in terms:
            reverse_map[term.lower()] = col
    return reverse_map

REVERSE_ENTITY_MAP = build_reverse_mapping()

# Aggregation keywords
AGGREGATION_KEYWORDS = {
    "average": "mean",
    "avg": "mean",
    "mean": "mean",
    "total": "sum",
    "sum": "sum",
    "count": "count",
    "number": "count",
    "minimum": "min",
    "min": "min",
    "maximum": "max",
    "max": "max",
    "median": "median"
}

# Comparison operators
COMPARISON_KEYWORDS = {
    "higher than": ">",
    "greater than": ">",
    "more than": ">",
    "above": ">",
    "over": ">",
    "lower than": "<",
    "less than": "<",
    "below": "<",
    "under": "<",
    "between": "between",
    "equal to": "=",
    "equals": "=",
    "same as": "="
}


class EntityExtractor:
    """Extracts entities (dataset columns) from natural language queries"""
    
    def __init__(self):
        self.entity_map = ENTITY_MAPPINGS
        self.reverse_map = REVERSE_ENTITY_MAP
        self.agg_keywords = AGGREGATION_KEYWORDS
        self.comp_keywords = COMPARISON_KEYWORDS
    
    def extract_entities(self, query):
        """
        Extract entities from a query string
        Returns a dictionary with extracted entities and metadata
        """
        query_lower = query.lower()
        extracted_entities = {
            "columns": [],
            "aggregations": [],
            "comparisons": [],
            "filters": []
        }
        
        # Special handling for "online vs store" pattern
        if "online" in query_lower and "store" in query_lower:
            # Extract both online and store spending columns
            if "spending" in query_lower or "spend" in query_lower:
                if "avg_online_spend" not in extracted_entities["columns"]:
                    extracted_entities["columns"].append("avg_online_spend")
                if "avg_store_spend" not in extracted_entities["columns"]:
                    extracted_entities["columns"].append("avg_store_spend")
            if "orders" in query_lower or "visits" in query_lower:
                if "monthly_online_orders" not in extracted_entities["columns"]:
                    extracted_entities["columns"].append("monthly_online_orders")
                if "monthly_store_visits" not in extracted_entities["columns"]:
                    extracted_entities["columns"].append("monthly_store_visits")
            extracted_entities["comparisons"].append("vs")
        
        # Extract column entities
        for term, column in self.reverse_map.items():
            if term in query_lower:
                if column not in extracted_entities["columns"]:
                    extracted_entities["columns"].append(column)
        
        # Extract aggregation functions
        for term, agg in self.agg_keywords.items():
            if term in query_lower:
                if agg not in extracted_entities["aggregations"]:
                    extracted_entities["aggregations"].append(agg)
        
        # Extract comparison values (simple numeric extraction)
        numbers = re.findall(r'\d+(?:\.\d+)?', query)
        for num in numbers:
            extracted_entities["filters"].append({
                "value": float(num),
                "operator": self._detect_operator(query_lower, num)
            })
        
        # Detect "vs" or "versus" for comparison
        if " vs " in query_lower or " versus " in query_lower or "compared to" in query_lower:
            extracted_entities["comparisons"].append("vs")
        
        # Detect "difference" or "difference between"
        if "difference" in query_lower or "different" in query_lower:
            extracted_entities["comparisons"].append("difference")
        
        return extracted_entities
    
    def _detect_operator(self, query, number):
        """Detect the comparison operator based on context"""
        for keyword, op in self.comp_keywords.items():
            if keyword in query:
                return op
        return "="
    
    def get_column_mapping(self):
        """Return the full entity mapping"""
        return self.entity_map


def extract_entities_from_query(query):
    """Convenience function to extract entities from a query"""
    extractor = EntityExtractor()
    return extractor.extract_entities(query)


if __name__ == "__main__":
    # Test the entity extractor
    extractor = EntityExtractor()
    
    test_queries = [
        "Show the trend of monthly online orders",
        "Compare online vs store spending by gender",
        "What is the average monthly income by city tier?",
        "Predict monthly online orders for next month",
        "Summarize customer demographics"
    ]
    
    for q in test_queries:
        print(f"\nQuery: {q}")
        result = extractor.extract_entities(q)
        print(f"Entities: {result}")

