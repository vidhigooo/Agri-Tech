"""
Test Client for Plant Disease Classifier API

This script tests the FastAPI server by sending a sample image
and printing the JSON response.

Prerequisites:
    1. The FastAPI server must be running (uvicorn api.main:app --reload)
    2. You need a test image to send

Usage:
    python test_api.py path/to/test_image.jpg

Or if no image path is provided, it will try to use a default test image.

What it does:
    - Sends the image to the /predict endpoint
    - Prints the full JSON response
    - Shows prediction results in a formatted way
"""
import requests
import sys
import os
import json
from pathlib import Path


# ============================================================================
# CONFIGURATION
# ============================================================================

API_BASE_URL = "http://localhost:8000"
PREDICT_ENDPOINT = f"{API_BASE_URL}/predict"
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


def test_prediction(image_path: str):
    """
    Test the prediction endpoint with an image
    
    Args:
        image_path: Path to the image file to test
    """
    print("=" * 80)
    print("TESTING PREDICTION ENDPOINT")
    print("=" * 80)
    
    # Check if image exists
    if not os.path.exists(image_path):
        print(f"ERROR: Image file not found: {image_path}")
        return False
    
    print(f"Image: {image_path}")
    print(f"File size: {os.path.getsize(image_path)} bytes")
    print()
    
    try:
        # Open and send the image
        with open(image_path, 'rb') as f:
            files = {'file': (os.path.basename(image_path), f, 'image/jpeg')}
            
            print(f"Sending POST request to {PREDICT_ENDPOINT}...")
            response = requests.post(PREDICT_ENDPOINT, files=files, timeout=30)
        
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
        print("PREDICTION RESULTS")
        print("=" * 80)
        
        if result.get('success'):
            print(f"✓ Success: {result['success']}")
            print(f"✓ Predicted Class: {result['predicted_class']}")
            print(f"✓ Confidence: {result['confidence']:.4f} ({result['confidence']*100:.2f}%)")
            print()
            
            if result.get('all_class_probabilities'):
                print("Top 5 Predictions:")
                # Sort by probability descending
                sorted_probs = sorted(
                    result['all_class_probabilities'].items(),
                    key=lambda x: x[1],
                    reverse=True
                )
                for i, (class_name, prob) in enumerate(sorted_probs[:5], 1):
                    print(f"  {i}. {class_name}: {prob:.4f} ({prob*100:.2f}%)")
        else:
            print(f"✗ Success: {result['success']}")
            print(f"✗ Error: {result.get('error', 'Unknown error')}")
        
        print("=" * 80)
        return result.get('success', False)
    
    except requests.exceptions.ConnectionError:
        print("ERROR: Could not connect to the server.")
        print(f"Please ensure the server is running at {API_BASE_URL}")
        return False
    except Exception as e:
        print(f"ERROR: {e}")
        import traceback
        traceback.print_exc()
        return False


def find_sample_image():
    """
    Try to find a sample image for testing
    
    Returns path to a sample image if found, None otherwise
    """
    # Look for common image locations
    search_paths = [
        "test_image.jpg",
        "sample.jpg",
        "test.png",
        "../test_image.jpg",
        "backend/test_image.jpg",
    ]
    
    for path in search_paths:
        if os.path.exists(path):
            return path
    
    return None


# ============================================================================
# MAIN
# ============================================================================

def main():
    """Main test function"""
    print("\n" + "=" * 80)
    print("PLANT DISEASE CLASSIFIER API - TEST CLIENT")
    print("=" * 80 + "\n")
    
    # Test 1: Health check
    if not test_health_check():
        print("\n⚠ Health check failed. Cannot proceed with prediction test.")
        print("Please start the server first.")
        sys.exit(1)
    
    print("✓ Server is healthy and ready\n")
    
    # Test 2: Prediction
    # Get image path from command line or find a sample
    if len(sys.argv) > 1:
        image_path = sys.argv[1]
    else:
        print("No image path provided as argument.")
        print("Usage: python test_api.py path/to/image.jpg")
        print("\nLooking for a sample image...")
        image_path = find_sample_image()
        
        if image_path is None:
            print("\n⚠ No sample image found.")
            print("\nTo test the prediction endpoint, run:")
            print("  python test_api.py path/to/your/image.jpg")
            print("\nSkipping prediction test.")
            sys.exit(0)
        else:
            print(f"Found sample image: {image_path}\n")
    
    # Run prediction test
    success = test_prediction(image_path)
    
    if success:
        print("\n✓ All tests passed!")
    else:
        print("\n✗ Tests failed")
        sys.exit(1)


if __name__ == "__main__":
    main()
