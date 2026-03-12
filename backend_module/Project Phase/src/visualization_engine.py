"""
Visualization Engine - Determines appropriate visualization type based on query and intent
"""

import re
from typing import Dict, Any, Optional


class VisualizationEngine:
    """
    Determines the best visualization type based on query context
    """
    
    # Intent-based default visualization rules
    # Updated: Trend and Predict should use Line Charts for time-series data
    intent_rules = {
        "Trend": "Line Chart",
        "Predict": "Line Chart",
        "Compare": "Bar Chart",
        "Summarise": "Pie Chart"
    }
    
    # Keywords that indicate specific visualization types
    viz_keywords = {
        "bar": "Bar Chart",
        "bar chart": "Bar Chart",
        "line": "Line Chart",
        "line chart": "Line Chart",
        "pie": "Pie Chart",
        "pie chart": "Pie Chart",
        "scatter": "Scatter Plot",
        "scatter plot": "Scatter Plot",
        "histogram": "Histogram",
        "box": "Box Plot",
        "box plot": "Box Plot",
        "area": "Area Chart",
        "area chart": "Area Chart",
        "heatmap": "Heatmap",
        "stacked": "Stacked Bar Chart",
        "donut": "Donut Chart",
        "bubble": "Bubble Chart",
        "radar": "Radar Chart"
    }
    
    # Column-based visualization suggestions
    column_viz_suggestions = {
        "income": "Bar Chart",
        "spend": "Bar Chart",
        "orders": "Line Chart",
        "visits": "Line Chart",
        "trend": "Line Chart",
        "age": "Histogram",
        "distribution": "Histogram",
        "percent": "Pie Chart",
        "proportion": "Pie Chart",
        "compare": "Bar Chart",
        "ratio": "Pie Chart"
    }
    
    def __init__(self):
        """Initialize the visualization engine"""
        self.intent_rules = self.intent_rules
        self.viz_keywords = self.viz_keywords
        self.column_viz_suggestions = self.column_viz_suggestions
    
    def process(self, query: str, intent: str, entities: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process query and determine visualization type
        """
        explicit_viz = self._detect_explicit_visualization(query)
        if explicit_viz:
            return {
                "visualization_type": explicit_viz,
                "reason": "Explicitly requested in query",
                "final_visualization": explicit_viz
            }
        
        default_viz = self.intent_rules.get(intent, "Bar Chart")
        column_viz = self._suggest_from_columns(entities.get("columns", []))
        
        if column_viz:
            final_viz = column_viz
            reason = "Suggested by column type"
        else:
            final_viz = default_viz
            reason = f"Default for {intent} intent"
        
        return {
            "visualization_type": final_viz,
            "reason": reason,
            "final_visualization": final_viz
        }
    
    def _detect_explicit_visualization(self, query: str) -> Optional[str]:
        """Detect if query explicitly mentions a visualization type"""
        query_lower = query.lower()
        for keyword, viz_type in self.viz_keywords.items():
            if keyword in query_lower:
                return viz_type
        return None
    
    def _suggest_from_columns(self, columns: list) -> Optional[str]:
        """Suggest visualization based on column names"""
        if not columns:
            return None
        columns_str = " ".join(columns).lower()
        for keyword, viz_type in self.column_viz_suggestions.items():
            if keyword in columns_str:
                return viz_type
        return None


def detect_visualization_from_query(query: str) -> Optional[str]:
    """Standalone function to detect visualization type from query"""
    engine = VisualizationEngine()
    return engine._detect_explicit_visualization(query)
