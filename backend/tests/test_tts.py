"""
Test Client for Text-to-Speech API

This script tests the TTS endpoint by sending sample text
and saving the generated audio to a file.

Usage:
    python test_tts.py
    
    OR with custom text:
    
    python test_tts.py "Your custom text here" en

What it does:
    - Sends text to /tts/speak endpoint
    - Receives base64-encoded audio
    - Decodes and saves audio to output.wav
    - Prints success/failure status
"""
import requests
import json
import sys
import base64
import os


# ============================================================================
# CONFIGURATION
# ============================================================================

API_BASE_URL = "http://localhost:8000"
TTS_ENDPOINT = f"{API_BASE_URL}/tts/speak"
HEALTH_ENDPOINT = f"{API_BASE_URL}/health"
OUTPUT_AUDIO_FILE = "tts_output.wav"


# ============================================================================
# TEST CASES
# ============================================================================

TEST_CASES = [
    {
        "name": "English - Simple Greeting",
        "text": "Hello! This is a test of the text to speech system.",
        "language": "en"
    },
    {
        "name": "English - Agriculture Info",
        "text": "The crop recommendation system suggests planting rice based on the soil nutrients and climate conditions.",
        "language": "en"
    },
    {
        "name": "Hindi - Simple Greeting",
        "text": "नमस्ते! यह टेक्स्ट टू स्पीच सिस्टम का परीक्षण है।",
        "language": "hi"
    }
]


# ============================================================================
# TEST FUNCTIONS
# ============================================================================

def test_health_check():
    """Test the health check endpoint"""
    print("=" * 80)
    print("TESTING HEALTH CHECK ENDPOINT")
    print("=" * 80)
    
    try:
        response = requests.get(HEALTH_ENDPOINT, timeout=5)
        print(f"Status Code: {response.status_code}")
        print(f"Response:")
        print(json.dumps(response.json(), indent=2))
        print()
        return response.status_code == 200
    except requests.exceptions.ConnectionError:
        print("ERROR: Could not connect to the server.")
        print(f"Please ensure the server is running at {API_BASE_URL}")
        print("\nTo start the server:")
        print("  cd backend")
        print("  uvicorn api.main:app --reload --host 0.0.0.0 --port 8000")
        return False
    except Exception as e:
        print(f"ERROR: {e}")
        return False


def test_tts(text: str, language: str = "en", test_name: str = "Custom Test"):
    """
    Test the TTS endpoint
    
    Args:
        text: Text to convert to speech
        language: Language code
        test_name: Name for this test case
    """
    print("=" * 80)
    print(f"TEST CASE: {test_name}")
    print("=" * 80)
    
    print(f"\nLanguage: {language}")
    print(f"Text: {text}")
    print()
    
    try:
        # Prepare request
        request_data = {
            "text": text,
            "language": language
        }
        
        print(f"Sending POST request to {TTS_ENDPOINT}...")
        print("(This may take a few seconds to generate speech)")
        print()
        
        response = requests.post(TTS_ENDPOINT, json=request_data, timeout=30)
        
        print(f"Status Code: {response.status_code}")
        print()
        
        # Parse JSON response
        result = response.json()
        
        print("=" * 80)
        print("RESPONSE (audio_base64 truncated)")
        print("=" * 80)
        
        # Print response without full base64 (too long)
        display_result = result.copy()
        if display_result.get('audio_base64'):
            audio_len = len(display_result['audio_base64'])
            display_result['audio_base64'] = f"<{audio_len} characters - base64 encoded audio>"
        
        print(json.dumps(display_result, indent=2))
        print()
        
        # Process results
        print("=" * 80)
        print("TTS RESULTS")
        print("=" * 80)
        
        if result.get('success'):
            print(f"✓ Success: {result['success']}")
            print(f"✓ Format: {result.get('format', 'unknown')}")
            print(f"✓ Language: {result.get('language', 'unknown')}")
            
            # Decode and save audio
            if result.get('audio_base64'):
                audio_data = base64.b64decode(result['audio_base64'])
                
                # Generate filename based on test name
                filename = f"tts_output_{language}_{len(os.listdir('.'))}.wav"
                
                with open(filename, 'wb') as f:
                    f.write(audio_data)
                
                file_size_kb = len(audio_data) / 1024
                print(f"✓ Audio saved to: {filename}")
                print(f"✓ File size: {file_size_kb:.2f} KB")
            else:
                print("✗ No audio data received")
        else:
            print(f"✗ Success: {result['success']}")
            print(f"✗ Error: {result.get('error', 'Unknown error')}")
        
        print("=" * 80)
        print()
        return result.get('success', False)
    
    except requests.exceptions.ConnectionError:
        print("ERROR: Could not connect to the server.")
        print(f"Please ensure the server is running at {API_BASE_URL}")
        return False
    except requests.exceptions.Timeout:
        print("ERROR: Request timed out.")
        print("TTS generation might be taking too long.")
        return False
    except Exception as e:
        print(f"ERROR: {e}")
        import traceback
        traceback.print_exc()
        return False


# ============================================================================
# MAIN
# ============================================================================

def main():
    """Main test function"""
    print("\n" + "=" * 80)
    print("TEXT-TO-SPEECH API - TEST CLIENT")
    print("=" * 80 + "\n")
    
    # Test 1: Health check
    if not test_health_check():
        print("\n⚠ Health check failed. Cannot proceed with TTS test.")
        print("Please start the server first.")
        return
    
    print("✓ Server is healthy and ready\n")
    
    # Check for custom text from command line
    if len(sys.argv) > 1:
        custom_text = sys.argv[1]
        custom_lang = sys.argv[2] if len(sys.argv) > 2 else "en"
        
        print(f"Using custom text: {custom_text}")
        print(f"Language: {custom_lang}\n")
        
        success = test_tts(custom_text, custom_lang, "Custom Input")
        
        if success:
            print("\n✓ TTS test PASSED")
        else:
            print("\n✗ TTS test FAILED")
        return
    
    # Test 2: Run all test cases
    success_count = 0
    for test_case in TEST_CASES:
        if test_tts(
            text=test_case["text"],
            language=test_case["language"],
            test_name=test_case["name"]
        ):
            success_count += 1
    
    # Summary
    print("=" * 80)
    print("TEST SUMMARY")
    print("=" * 80)
    print(f"Total tests: {len(TEST_CASES)}")
    print(f"Passed: {success_count}")
    print(f"Failed: {len(TEST_CASES) - success_count}")
    print("=" * 80)
    
    if success_count == len(TEST_CASES):
        print("\n✓ All tests passed!")
        print(f"\nGenerated audio files saved in current directory (tts_output_*.wav)")
    else:
        print("\n✗ Some tests failed")


if __name__ == "__main__":
    main()
