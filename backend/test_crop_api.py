"""
Test Client for Crop Recommendation API

This script tests the crop recommendation endpoint by sending sample
soil and climate data and printing the JSON response.

Usage:
    python test_crop_api.py

What it does:
    - Sends soil and climate parameters to the /recommend-crop endpoint
    - Prints the full JSON response
    - Shows recommendation results in a formatted way
"""
import requests
import json


# ============================================================================
# CONFIGURATION
# ============================================================================

API_BASE_URL = "http://localhost:8000"
RECOMMEND_ENDPOINT = f"{API_BASE_URL}/recommend-crop"
HEALTH_ENDPOINT = f"{API_BASE_URL}/health"


# ============================================================================
# TEST DATA
# ============================================================================

# Sample test cases from the Crop_Recommendation notebook
TEST_CASES = [
    {
        "name": "High Nitrogen, Moderate Conditions",
        "data": {
            "N": 90,
            "P": 42,
            "K": 43,
            "temperature": 20.87,
            "humidity": 82.0,
            "ph": 6.5,
            "rainfall": 202.93
        }
    },
    {
        "name": "Low Nutrients, Hot Climate",
        "data": {
            "N": 50,
            "P": 20,
            "K": 25,
            "temperature": 30.0,
            "humidity": 65.0,
            "ph": 7.5,
            "rainfall": 100.0
        }
    },
    {
        "name": "High Nutrients, Cool & Humid",
        "data": {
            "N": 100,
            "P": 60,
            "K": 45,
            "temperature": 18.0,
            "humidity": 90.0,
            "ph": 5.8,
            "rainfall": 250.0
        }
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


def test_crop_recommendation(test_case):
    """
    Test the crop recommendation endpoint
    
    Args:
        test_case: Dictionary with 'name' and 'data' keys
    """
    print("=" * 80)
    print(f"TEST CASE: {test_case['name']}")
    print("=" * 80)
    
    data = test_case['data']
    
    print("\nInput Features:")
    for key, value in data.items():
        print(f"  {key}: {value}")
    print()
    
    try:
        print(f"Sending POST request to {RECOMMEND_ENDPOINT}...")
        response = requests.post(RECOMMEND_ENDPOINT, json=data, timeout=10)
        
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
        print("RECOMMENDATION RESULTS")
        print("=" * 80)
        
        if result.get('success'):
            print(f"✓ Success: {result['success']}")
            print(f"✓ Recommended Crop: {result['recommended_crop']}")
            print(f"✓ Confidence: {result['confidence']:.4f} ({result['confidence']*100:.2f}%)")
            print()
            
            if result.get('all_crop_probabilities'):
                print("Top 5 Crop Recommendations:")
                # Sort by probability descending
                sorted_crops = sorted(
                    result['all_crop_probabilities'].items(),
                    key=lambda x: x[1],
                    reverse=True
                )
                for i, (crop, prob) in enumerate(sorted_crops[:5], 1):
                    print(f"  {i}. {crop}: {prob:.4f} ({prob*100:.2f}%)")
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
    print("CROP RECOMMENDATION API - TEST CLIENT")
    print("=" * 80 + "\n")
    
    # Test 1: Health check
    if not test_health_check():
        print("\n⚠ Health check failed. Cannot proceed with recommendation test.")
        print("Please start the server first.")
        return
    
    print("✓ Server is healthy and ready\n")
    
    # Test 2: Crop recommendations
    success_count = 0
    for test_case in TEST_CASES:
        if test_crop_recommendation(test_case):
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
    else:
        print("\n✗ Some tests failed")


if __name__ == "__main__":
    main()
