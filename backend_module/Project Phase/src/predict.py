import pickle
import pandas as pd
import json

# Load model
with open("models/shopping_preference_model.pkl", "rb") as f:
    model = pickle.load(f)

# Example input
sample = {
"age":56,
"monthly_income":221111,
"daily_internet_hours":6.5,
"smartphone_usage_years":12,
"social_media_hours":0.7,
"online_payment_trust_score":1,
"tech_savvy_score":6,
"monthly_online_orders":16,
"monthly_store_visits":16,
"avg_online_spend":28551,
"avg_store_spend":144092,
"discount_sensitivity":2,
"return_frequency":3,
"avg_delivery_days":2,
"delivery_fee_sensitivity":6,
"free_return_importance":7,
"product_availability_online":7,
"impulse_buying_score":1,
"need_touch_feel_score":3,
"brand_loyalty_score":6,
"environmental_awareness":5,
"time_pressure_level":2,
"gender":2,
"city_tier":3
}

df_input = pd.DataFrame([sample])

prediction = model.predict(df_input)[0]

mapping = {0:"Online",1:"Hybrid",2:"Store"}

result = mapping[prediction]

forecast_statement = f"Based on customer behavioral patterns, predicted shopping preference next month ~ {result}"

output = {
    "prediction": result,
    "forecast_statement": forecast_statement
}

with open("reports/prediction_output.json","w") as f:
    json.dump(output, f, indent=4)

print(output)