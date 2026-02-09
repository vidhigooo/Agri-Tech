"""
Test script for LLM API endpoints

This script tests the LLM generation endpoints with both text and voice inputs.

Usage:
    python test_llm_api.py

Requirements:
    - Server running at http://localhost:8000
    - requests library installed
"""
import requests
import json
import os
from pathlib import Path


# API base URL
BASE_URL = "http://localhost:8000"
LLM_ENDPOINT = f"{BASE_URL}/llm/generate"
LLM_TEXT_ONLY_ENDPOINT = f"{BASE_URL}/llm/generate-text"


def test_text_input():
    """Test LLM endpoint with direct text input"""
    print("\n" + "=" * 80)
    print("TEST 1: Text Input to LLM")
    print("=" * 80)
    
    # Prepare text data
    data = {
        "text": "What is photosynthesis? Explain briefly.",
        "max_tokens": 256,
        "temperature": 0.7
    }
    
    try:
        print("\nSending request with text input...")
        print(f"Input text: {data['text']}")
        
        response = requests.post(
            LLM_ENDPOINT,
            data=data
        )
        
        print(f"\nStatus Code: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print("\n✓ SUCCESS!")
            print(f"\nResponse:")
            print(f"  - Input Type: {result.get('input_type')}")
            print(f"  - Success: {result.get('success')}")
            print(f"  - Tokens Generated: {result.get('tokens_generated')}")
            print(f"  - Finish Reason: {result.get('finish_reason')}")
            print(f"\n  - Generated Text:\n    {result.get('text')}")
            
            if result.get('error'):
                print(f"  - Error: {result.get('error')}")
        else:
            print(f"\n✗ FAILED!")
            print(f"Response: {response.text}")
    
    except requests.exceptions.ConnectionError:
        print("\n✗ CONNECTION ERROR!")
        print("Make sure the server is running at http://localhost:8000")
        print("Start the server with: uvicorn api.main:app --reload --host 0.0.0.0 --port 8000")
    
    except Exception as e:
        print(f"\n✗ ERROR: {e}")


def test_text_input_with_system_prompt():
    """Test LLM endpoint with text input and system prompt"""
    print("\n" + "=" * 80)
    print("TEST 2: Text Input with System Prompt")
    print("=" * 80)
    
    # Prepare text data with system prompt
    data = {
        "text": "How do I protect crops from pests?",
        "max_tokens": 300,
        "temperature": 0.8,
        "system_prompt": "You are a helpful agricultural assistant with expertise in farming."
    }
    
    try:
        print("\nSending request with text input and system prompt...")
        print(f"Input text: {data['text']}")
        print(f"System prompt: {data['system_prompt']}")
        
        response = requests.post(
            LLM_ENDPOINT,
            data=data
        )
        
        print(f"\nStatus Code: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print("\n✓ SUCCESS!")
            print(f"\nResponse:")
            print(f"  - Input Type: {result.get('input_type')}")
            print(f"  - Success: {result.get('success')}")
            print(f"  - Tokens Generated: {result.get('tokens_generated')}")
            print(f"\n  - Generated Text:\n    {result.get('text')}")
        else:
            print(f"\n✗ FAILED!")
            print(f"Response: {response.text}")
    
    except Exception as e:
        print(f"\n✗ ERROR: {e}")


def test_json_text_endpoint():
    """Test LLM text-only endpoint with JSON input"""
    print("\n" + "=" * 80)
    print("TEST 3: JSON Text-Only Endpoint")
    print("=" * 80)
    
    # Prepare JSON data
    data = {
        "text": "What are the benefits of organic farming?",
        "max_tokens": 200,
        "temperature": 0.7,
        "system_prompt": "You are an agricultural expert."
    }
    
    try:
        print("\nSending JSON request to text-only endpoint...")
        print(f"Input text: {data['text']}")
        
        response = requests.post(
            LLM_TEXT_ONLY_ENDPOINT,
            json=data,
            headers={"Content-Type": "application/json"}
        )
        
        print(f"\nStatus Code: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print("\n✓ SUCCESS!")
            print(f"\nResponse:")
            print(f"  - Input Type: {result.get('input_type')}")
            print(f"  - Success: {result.get('success')}")
            print(f"  - Tokens Generated: {result.get('tokens_generated')}")
            print(f"\n  - Generated Text:\n    {result.get('text')}")
        else:
            print(f"\n✗ FAILED!")
            print(f"Response: {response.text}")
    
    except Exception as e:
        print(f"\n✗ ERROR: {e}")


def test_audio_input():
    """Test LLM endpoint with audio input"""
    print("\n" + "=" * 80)
    print("TEST 4: Audio Input to LLM (Voice + STT + LLM)")
    print("=" * 80)
    
    # Check if test audio file exists
    audio_file_path = "test_audio.wav"
    
    if not os.path.exists(audio_file_path):
        print(f"\n⚠ WARNING: Audio file not found at '{audio_file_path}'")
        print("Skipping audio test. To test audio input:")
        print("1. Record a short audio file (e.g., asking 'What is sustainable farming?')")
        print("2. Save it as 'test_audio.wav' in the backend directory")
        print("3. Run this test again")
        return
    
    try:
        print(f"\nSending request with audio file: {audio_file_path}")
        
        # Prepare multipart form data
        with open(audio_file_path, 'rb') as audio_file:
            files = {
                'audio': ('test_audio.wav', audio_file, 'audio/wav')
            }
            data = {
                'max_tokens': 300,
                'temperature': 0.7
            }
            
            response = requests.post(
                LLM_ENDPOINT,
                files=files,
                data=data
            )
        
        print(f"\nStatus Code: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print("\n✓ SUCCESS!")
            print(f"\nResponse:")
            print(f"  - Input Type: {result.get('input_type')}")
            print(f"  - Success: {result.get('success')}")
            print(f"  - Transcribed Text: {result.get('transcribed_text')}")
            print(f"  - Tokens Generated: {result.get('tokens_generated')}")
            print(f"\n  - Generated Text:\n    {result.get('text')}")
        else:
            print(f"\n✗ FAILED!")
            print(f"Response: {response.text}")
    
    except Exception as e:
        print(f"\n✗ ERROR: {e}")


def test_error_cases():
    """Test error handling"""
    print("\n" + "=" * 80)
    print("TEST 5: Error Handling (No Input)")
    print("=" * 80)
    
    try:
        print("\nSending request with no input (should fail)...")
        
        response = requests.post(LLM_ENDPOINT, data={})
        
        print(f"\nStatus Code: {response.status_code}")
        
        if response.status_code == 400:
            print("\n✓ CORRECTLY REJECTED!")
            print(f"Response: {response.json()}")
        else:
            print(f"\n✗ UNEXPECTED STATUS CODE")
            print(f"Response: {response.text}")
    
    except Exception as e:
        print(f"\n✗ ERROR: {e}")
    
    print("\n" + "=" * 80)
    print("TEST 6: Error Handling (Both Text and Audio)")
    print("=" * 80)
    
    try:
        print("\nSending request with both text and audio (should fail)...")
        
        # Create a dummy audio file in memory
        dummy_audio = b"dummy audio data"
        
        files = {
            'audio': ('test.wav', dummy_audio, 'audio/wav')
        }
        data = {
            'text': 'Some text'
        }
        
        response = requests.post(LLM_ENDPOINT, files=files, data=data)
        
        print(f"\nStatus Code: {response.status_code}")
        
        if response.status_code == 400:
            print("\n✓ CORRECTLY REJECTED!")
            print(f"Response: {response.json()}")
        else:
            print(f"\n✗ UNEXPECTED STATUS CODE")
            print(f"Response: {response.text}")
    
    except Exception as e:
        print(f"\n✗ ERROR: {e}")


def main():
    """Run all tests"""
    print("\n" + "=" * 80)
    print("LLM API ENDPOINT TESTS")
    print("=" * 80)
    print(f"\nTesting server at: {BASE_URL}")
    print("\nMake sure the server is running with:")
    print("  uvicorn api.main:app --reload --host 0.0.0.0 --port 8000")
    
    # Run tests
    test_text_input()
    test_text_input_with_system_prompt()
    test_json_text_endpoint()
    test_audio_input()
    test_error_cases()
    
    print("\n" + "=" * 80)
    print("ALL TESTS COMPLETED")
    print("=" * 80 + "\n")


if __name__ == "__main__":
    main()
