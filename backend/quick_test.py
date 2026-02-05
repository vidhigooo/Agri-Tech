"""Quick test of crop recommendation endpoint"""
import requests
import json

# Test health check
print("Testing /health endpoint...")
response = requests.get("http://127.0.0.1:8000/health")
print(json.dumps(response.json(), indent=2))
print()

# Test crop recommendation
print("Testing /recommend-crop endpoint...")
test_data = {
    "N": 90,
    "P": 42,
    "K": 43,
    "temperature": 20.87,
    "humidity": 82.0,
    "ph": 6.5,
    "rainfall": 202.93
}

response = requests.post("http://127.0.0.1:8000/recommend-crop", json=test_data)
print(f"Status Code: {response.status_code}")
print(json.dumps(response.json(), indent=2))
