"""
Simple quick test for LLM endpoint
"""
import requests
import json

print("\n" + "="*60)
print("SIMPLE LLM TEST")
print("="*60)

try:
    print("\nTesting /llm/generate with text input...")
    response = requests.post(
        "http://localhost:8000/llm/generate",
        data={"text": "Hello, how are you?"},
        timeout=30
    )
    
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        result = response.json()
        print(f"\n✓ SUCCESS!")
        print(f"Generated text: {result.get('text')}")
        print(f"Tokens: {result.get('tokens_generated')}")
        print(f"Input type: {result.get('input_type')}")
    else:
        print(f"\n✗ FAILED: {response.text}")
        
except requests.exceptions.ConnectionError:
    print("\n✗ Server not running!")
    print("Start with: python run_server.py")
except Exception as e:
    print(f"\n✗ Error: {e}")

print("="*60 + "\n")
