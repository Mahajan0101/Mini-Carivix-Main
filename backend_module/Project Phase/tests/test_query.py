"""Test query endpoint"""
import requests
import json

url = "http://localhost:8000/process/query"
data = {
    "query": "Show the trend of monthly online orders",
    "generate_visualization": True,
    "save_outputs": False
}

response = requests.post(url, json=data)
print(f"Status: {response.status_code}")
result = response.json()
print(f"Intent: {result.get('intent')}")
print(f"Visualization: {result.get('visualization_type')}")
print(f"Summary: {result.get('summary', '')[:200]}...")

