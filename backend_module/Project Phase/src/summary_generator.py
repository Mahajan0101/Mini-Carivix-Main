"""
Summary Generator for the Intelligent Query Processing System
Generates textual insights and summaries based on analyzed data
"""

import pandas as pd
import numpy as np


class SummaryGenerator:
    """Generates human-readable summaries from analyzed data"""
    
    def __init__(self):
        # Column display names for human-friendly output
        self.column_display_names = {
            "age": "Age",
            "monthly_income": "Monthly Income",
            "daily_internet_hours": "Daily Internet Hours",
            "smartphone_usage_years": "Smartphone Usage (Years)",
            "social_media_hours": "Social Media Hours",
            "online_payment_trust_score": "Online Payment Trust Score",
            "tech_savvy_score": "Tech Savviness Score",
            "monthly_online_orders": "Monthly Online Orders",
            "monthly_store_visits": "Monthly Store Visits",
            "avg_online_spend": "Average Online Spend",
            "avg_store_spend": "Average Store Spend",
            "discount_sensitivity": "Discount Sensitivity",
            "return_frequency": "Return Frequency",
            "avg_delivery_days": "Average Delivery Days",
            "delivery_fee_sensitivity": "Delivery Fee Sensitivity",
            "free_return_importance": "Free Return Importance",
            "product_availability_online": "Product Availability (Online)",
            "impulse_buying_score": "Impulse Buying Score",
            "need_touch_feel_score": "Need Touch-Feel Score",
            "brand_loyalty_score": "Brand Loyalty Score",
            "environmental_awareness": "Environmental Awareness",
            "time_pressure_level": "Time Pressure Level",
            "gender": "Gender",
            "city_tier": "City Tier",
            "shopping_preference": "Shopping Preference"
        }
    
    def generate_summary(self, intent, entities, visualization, data):
        """
        Generate a textual summary based on the analysis
        
        Args:
            intent: Detected intent (Trend, Predict, Compare, Summarise)
            entities: Extracted entities from query
            visualization: Selected visualization type
            data: Processed DataFrame for visualization
        
        Returns:
            Human-readable summary string
        """
        columns = entities.get("columns", [])
        
        if intent == "Trend":
            return self._generate_trend_summary(columns, data, visualization)
        elif intent == "Predict":
            return self._generate_predict_summary(columns, data, visualization)
        elif intent == "Compare":
            return self._generate_compare_summary(columns, data, visualization)
        elif intent == "Summarise":
            return self._generate_summarise_summary(columns, data, visualization)
        
        return self._generate_default_summary(columns, data)
    
    def _generate_trend_summary(self, columns, data, visualization):
        """Generate summary for trend analysis"""
        if not columns:
            return "Trend analysis shows patterns over the dataset."
        
        col = columns[0]
        col_name = self.column_display_names.get(col, col)
        
        if data is not None and len(data) > 0 and col in data.columns:
            mean_val = data[col].mean()
            std_val = data[col].std()
            min_val = data[col].min()
            max_val = data[col].max()
            median_val = data[col].median()
            
            # Calculate trend direction
            if len(data) > 1:
                first_half_mean = data[col].iloc[:len(data)//2].mean()
                second_half_mean = data[col].iloc[len(data)//2:].mean()
                if second_half_mean > first_half_mean:
                    trend = "increasing"
                    change_pct = ((second_half_mean - first_half_mean) / first_half_mean) * 100
                elif second_half_mean < first_half_mean:
                    trend = "decreasing"
                    change_pct = ((first_half_mean - second_half_mean) / first_half_mean) * 100
                else:
                    trend = "stable"
                    change_pct = 0
            else:
                trend = "insufficient data"
                change_pct = 0
            
            return (f"📈 TREND ANALYSIS for {col_name}:\n"
                    f"   • Average: {mean_val:.2f}\n"
                    f"   • Median: {median_val:.2f}\n"
                    f"   • Range: {min_val:.2f} to {max_val:.2f}\n"
                    f"   • Standard Deviation: {std_val:.2f}\n"
                    f"   • Trend Direction: {trend.title()} ({abs(change_pct):.1f}% change)\n"
                    f"   • Visualization: {visualization}")
        
        return f"📈 TREND ANALYSIS for {col_name}: The data shows patterns that are best visualized using {visualization}."
    
    def _generate_predict_summary(self, columns, data, visualization):
        """Generate summary for prediction analysis"""
        if not columns:
            return "Prediction analysis based on historical data patterns."
        
        col = columns[0]
        col_name = self.column_display_names.get(col, col)
        
        if data is not None and len(data) > 0 and col in data.columns:
            mean_val = data[col].mean()
            std_val = data[col].std()
            
            # Simple linear trend projection
            if len(data) > 10:
                x = np.arange(len(data))
                coeffs = np.polyfit(x, data[col].values, 1)
                slope = coeffs[0]
                future_value = data[col].iloc[-1] + slope * 3  # Predict 3 periods ahead
                
                if slope > 0:
                    prediction_trend = "upward"
                elif slope < 0:
                    prediction_trend = "downward"
                else:
                    prediction_trend = "stable"
                
                return (f"🔮 PREDICTION for {col_name}:\n"
                        f"   • Current Average: {mean_val:.2f}\n"
                        f"   • Standard Deviation: {std_val:.2f}\n"
                        f"   • Trend Slope: {slope:.4f} per period\n"
                        f"   • Predicted Value (3 periods): {future_value:.2f}\n"
                        f"   • Expected Trend: {prediction_trend.title()}\n"
                        f"   • Visualization: {visualization}")
            else:
                return (f"🔮 PREDICTION for {col_name}:\n"
                        f"   • Average: {mean_val:.2f}\n"
                        f"   • Standard Deviation: {std_val:.2f}\n"
                        f"   • Visualization: {visualization}")
        
        return f"🔮 PREDICTION for {col_name}: Based on the model, future values are predicted and visualized using {visualization}."
    
    def _generate_compare_summary(self, columns, data, visualization):
        """Generate summary for comparison analysis"""
        if not columns:
            return "Comparison analysis shows differences between groups."
        
        col_name = ", ".join([self.column_display_names.get(c, c) for c in columns])
        
        if data is not None and len(data) > 0:
            # Find numeric columns for comparison
            numeric_cols = [c for c in columns if c in data.columns and data[c].dtype in ['int64', 'float64']]
            categorical_cols = [c for c in columns if c in data.columns and data[c].dtype == 'object']
            
            if numeric_cols and categorical_cols:
                # Group by categorical column and get statistics
                cat_col = categorical_cols[0]
                num_col = numeric_cols[0]
                
                grouped = data.groupby(cat_col)[num_col].agg(['mean', 'std', 'count'])
                grouped = grouped.sort_values('mean', ascending=False)
                
                summary = f"📊 COMPARISON ANALYSIS: {col_name}\n"
                summary += f"   Grouped by: {self.column_display_names.get(cat_col, cat_col)}\n\n"
                
                for idx, row in grouped.iterrows():
                    summary += f"   • {idx}: Mean={row['mean']:.2f}, Std={row['std']:.2f}, Count={int(row['count'])}\n"
                
                # Find highest and lowest
                highest = grouped.index[0]
                lowest = grouped.index[-1]
                highest_val = grouped.loc[highest, 'mean']
                lowest_val = grouped.loc[lowest, 'mean']
                diff_pct = ((highest_val - lowest_val) / lowest_val) * 100
                
                summary += f"\n   📌 Key Finding: {highest} has the highest average ({highest_val:.2f})\n"
                summary += f"      compared to {lowest} ({lowest_val:.2f})\n"
                summary += f"      Difference: {diff_pct:.1f}%\n"
                summary += f"   Visualization: {visualization}"
                
                return summary
            
            elif numeric_cols:
                # Just numeric columns - compare them
                stats = data[numeric_cols].describe()
                summary = f"📊 COMPARISON ANALYSIS: {col_name}\n\n"
                
                for col in numeric_cols:
                    mean_val = data[col].mean()
                    summary += f"   • {self.column_display_names.get(col, col)}: Average = {mean_val:.2f}\n"
                
                summary += f"\n   Visualization: {visualization}"
                return summary
        
        return f"📊 COMPARISON ANALYSIS of {col_name}: Shows differences between categories using {visualization}."
    
    def _generate_summarise_summary(self, columns, data, visualization):
        """Generate summary for summarization"""
        if not columns:
            # Overall summary
            if data is not None and len(data) > 0:
                total_records = len(data)
                num_cols = len(data.select_dtypes(include=[np.number]).columns)
                cat_cols = len(data.select_dtypes(include=['object']).columns)
                
                summary = f"📋 SUMMARY OF CUSTOMER DATA\n"
                summary += f"   • Total Records: {total_records:,}\n"
                summary += f"   • Numeric Attributes: {num_cols}\n"
                summary += f"   • Categorical Attributes: {cat_cols}\n"
                summary += f"   • Total Attributes: {len(data.columns)}\n\n"
                
                # Key statistics for main numeric columns
                main_cols = ['monthly_income', 'monthly_online_orders', 'avg_online_spend', 'avg_store_spend']
                existing_main_cols = [c for c in main_cols if c in data.columns]
                
                if existing_main_cols:
                    summary += "   Key Statistics:\n"
                    for col in existing_main_cols[:4]:
                        mean_val = data[col].mean()
                        summary += f"   • {self.column_display_names.get(col, col)}: Avg = {mean_val:.2f}\n"
                
                summary += f"\n   Visualization: {visualization}"
                return summary
            return "📋 Summary of the dataset shows overall customer behavior patterns."
        
        col_name = ", ".join([self.column_display_names.get(c, c) for c in columns])
        
        if data is not None and len(data) > 0:
            numeric_cols = [c for c in columns if c in data.columns and data[c].dtype in ['int64', 'float64']]
            
            if numeric_cols:
                summary = f"📋 SUMMARY: {col_name}\n\n"
                for col in numeric_cols:
                    stats = data[col].describe()
                    summary += f"   {self.column_display_names.get(col, col)}:\n"
                    summary += f"      • Mean: {stats['mean']:.2f}\n"
                    summary += f"      • Median: {data[col].median():.2f}\n"
                    summary += f"      • Std Dev: {stats['std']:.2f}\n"
                    summary += f"      • Min: {stats['min']:.2f}\n"
                    summary += f"      • Max: {stats['max']:.2f}\n"
                
                summary += f"\n   Visualization: {visualization}"
                return summary
        
        return f"📋 Summary of {col_name}: Provides an overview of the data using {visualization}."
    
    def _generate_default_summary(self, columns, data):
        """Generate default summary"""
        if data is not None and len(data) > 0:
            return f"Analysis of {len(data)} records across {len(columns)} variables."
        return "Analysis complete based on the provided query."
    
    def generate_json_output(self, intent, entities, visualization, data, summary):
        """
        Generate structured JSON output
        
        Args:
            intent: Detected intent
            entities: Extracted entities
            visualization: Selected visualization
            data: Processed data
            summary: Generated summary text
        
        Returns:
            Dictionary with structured JSON output
        """
        json_output = {
            "intent": intent,
            "entities": {
                "columns": entities.get("columns", []),
                "aggregations": entities.get("aggregations", []),
                "filters": entities.get("filters", [])
            },
            "visualization": visualization,
            "summary": summary,
            "data": {}
        }
        
        # Add processed data to JSON (limit rows for large datasets)
        if data is not None and len(data) > 0:
            # Convert to dict and limit to first 100 rows
            json_output["data"] = data.head(100).to_dict(orient='records')
            json_output["data_info"] = {
                "total_rows": len(data),
                "displayed_rows": min(100, len(data)),
                "columns": list(data.columns)
            }
        
        return json_output


def generate_summary(intent, entities, visualization, data):
    """Convenience function to generate summary"""
    generator = SummaryGenerator()
    return generator.generate_summary(intent, entities, visualization, data)


def generate_json_output(intent, entities, visualization, data, summary):
    """Convenience function to generate JSON output"""
    generator = SummaryGenerator()
    return generator.generate_json_output(intent, entities, visualization, data, summary)


if __name__ == "__main__":
    # Test the summary generator
    import pandas as pd
    
    generator = SummaryGenerator()
    
    # Create sample data
    sample_data = pd.DataFrame({
        "monthly_income": [50000, 60000, 70000, 55000, 65000],
        "monthly_online_orders": [5, 6, 7, 4, 8],
        "gender": ["Male", "Female", "Male", "Female", "Male"]
    })
    
    test_cases = [
        ("Trend", {"columns": ["monthly_online_orders"], "aggregations": [], "filters": []}, "Line Chart"),
        ("Compare", {"columns": ["monthly_income", "gender"], "aggregations": [], "filters": []}, "Bar Chart"),
        ("Summarise", {"columns": ["monthly_income"], "aggregations": [], "filters": []}, "Histogram"),
    ]
    
    for intent, entities, viz in test_cases:
        summary = generator.generate_summary(intent, entities, viz, sample_data)
        print(f"\nIntent: {intent}")
        print(f"Summary: {summary}")

