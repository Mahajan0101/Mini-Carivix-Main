import requests

# Test the health endpoint
r = requests.get('http://127.0.0.1:8000/health')
print("Health Check Response:")
print(r.json())

print("\n" + "="*50)

# Test the root endpoint
r = requests.get('http://127.0.0.1:8000/')
print("\nRoot Endpoint Response:")
print(r.json())

print("\n" + "="*50)

# Test query processing endpoint
query_data = {
    "query": "Show the trend of monthly online orders",
    "generate_visualization": True,
    "save_outputs": False
}

r = requests.post('http://127.0.0.1:8000/process/query', json=query_data)
print("\nQuery Processing Response:")
response = r.json()
print(f"Intent: {response.get('intent')}")
print(f"Entities: {response.get('entities')}")
print(f"Visualization Type: {response.get('visualization_type')}")
print(f"Summary: {response.get('summary')[:100]}..." if response.get('summary') else "Summary: None")
