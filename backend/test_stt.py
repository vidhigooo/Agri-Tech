"""
Test Client for Speech-to-Text API

This script tests the STT endpoint by uploading an audio file
and printing the transcription result.

Usage:
    python test_stt.py <path_to_audio_file.mp3>
    
    OR
    
    python test_stt.py  (uses default test audio if available)

What it does:
    - Sends audio file to /stt/transcribe endpoint
    - Prints the JSON response with transcription
    - Shows detected language and success status
"""
import requests
import json
import sys
import os


# ============================================================================
# CONFIGURATION
# ============================================================================

API_BASE_URL = "http://localhost:8000"
TRANSCRIBE_ENDPOINT = f"{API_BASE_URL}/stt/transcribe"
HEALTH_ENDPOINT = f"{API_BASE_URL}/health"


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


def test_transcription(audio_file_path):
    """
    Test the STT transcription endpoint
    
    Args:
        audio_file_path: Path to audio file to transcribe
    """
    print("=" * 80)
    print("TESTING SPEECH-TO-TEXT TRANSCRIPTION")
    print("=" * 80)
    
    if not os.path.exists(audio_file_path):
        print(f"ERROR: Audio file not found: {audio_file_path}")
        print("\nPlease provide a valid audio file path.")
        print("Supported formats: mp3, wav, m4a, flac, ogg, webm")
        return False
    
    file_size_mb = os.path.getsize(audio_file_path) / (1024 * 1024)
    print(f"\nAudio File: {audio_file_path}")
    print(f"File Size: {file_size_mb:.2f} MB")
    print()
    
    try:
        # Open and send the audio file
        with open(audio_file_path, 'rb') as audio_file:
            files = {'audio': (os.path.basename(audio_file_path), audio_file, 'audio/mpeg')}
            
            print(f"Sending POST request to {TRANSCRIBE_ENDPOINT}...")
            print("(This may take a few seconds depending on audio length)")
            print()
            
            response = requests.post(TRANSCRIBE_ENDPOINT, files=files, timeout=60)
        
        print(f"Status Code: {response.status_code}")
        print()
        
        # Parse JSON response
        result = response.json()
        
        print("=" * 80)
        print("RAW JSON RESPONSE")
        print("=" * 80)
        print(json.dumps(result, indent=2))
        print()
        
        # Pretty print the results
        print("=" * 80)
        print("TRANSCRIPTION RESULTS")
        print("=" * 80)
        
        if result.get('success'):
            print(f"✓ Success: {result['success']}")
            print(f"✓ Language: {result.get('language', 'unknown')}")
            print()
            print("Transcript:")
            print("-" * 80)
            print(result.get('transcript', ''))
            print("-" * 80)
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
        print("Audio file might be too large or server is processing slowly.")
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
    print("SPEECH-TO-TEXT API - TEST CLIENT")
    print("=" * 80 + "\n")
    
    # Get audio file path from command line or use default
    if len(sys.argv) > 1:
        audio_file = sys.argv[1]
    else:
        print("Usage: python test_stt.py <path_to_audio_file.mp3>")
        print()
        print("Example:")
        print("  python test_stt.py sample.mp3")
        print("  python test_stt.py C:\\path\\to\\audio.wav")
        print()
        
        # Try to find a sample audio file in common locations
        possible_files = [
            "test_audio.mp3",
            "sample.mp3",
            "../test_audio.mp3",
        ]
        
        audio_file = None
        for f in possible_files:
            if os.path.exists(f):
                audio_file = f
                print(f"Found sample audio file: {audio_file}")
                break
        
        if not audio_file:
            print("No audio file specified and no sample file found.")
            print("Please provide an audio file path as an argument.")
            return
    
    # Test 1: Health check
    if not test_health_check():
        print("\n⚠ Health check failed. Cannot proceed with transcription test.")
        print("Please start the server first.")
        return
    
    print("✓ Server is healthy and ready\n")
    
    # Test 2: Transcription
    success = test_transcription(audio_file)
    
    # Summary
    print("=" * 80)
    print("TEST SUMMARY")
    print("=" * 80)
    if success:
        print("✓ Transcription test PASSED")
    else:
        print("✗ Transcription test FAILED")
    print("=" * 80)


if __name__ == "__main__":
    main()
