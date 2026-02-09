"""
Test script for Crop Recommendation API

Tests the new /crop/* endpoints
"""
import requests
import json

# API base URL
BASE_URL = "http://localhost:8000"


def test_health():
    """Test the crop recommendation health endpoint"""
    print("\n" + "="*80)
    print("Testing /crop/health endpoint")
    print("="*80)
    
    try:
        response = requests.get(f"{BASE_URL}/crop/health")
        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        return response.status_code == 200
    except Exception as e:
        print(f"ERROR: {e}")
        return False


def test_features():
    """Test the features endpoint"""
    print("\n" + "="*80)
    print("Testing /crop/features endpoint")
    print("="*80)
    
    try:
        response = requests.get(f"{BASE_URL}/crop/features")
        print(f"Status Code: {response.status_code}")
        data = response.json()
        print(f"\nRequired Features:")
        for feature in data.get('required_features', []):
            print(f"  {feature['name']:15s} - {feature['description']} ({feature['unit']})")
        print(f"\nExample Input:")
        print(f"  {json.dumps(data.get('example'), indent=2)}")
        return response.status_code == 200
    except Exception as e:
        print(f"ERROR: {e}")
        return False


def test_crops():
    """Test getting available crops"""
    print("\n" + "="*80)
    print("Testing /crop/crops endpoint")
    print("="*80)
    
    try:
        response = requests.get(f"{BASE_URL}/crop/crops")
        print(f"Status Code: {response.status_code}")
        data = response.json()
        if data.get('success'):
            crops = data.get('crops', [])
            print(f"\nTotal Crops: {len(crops)}")
            print(f"Available Crops: {', '.join(crops)}")
        else:
            print(f"Error: {data.get('error')}")
        return response.status_code == 200
    except Exception as e:
        print(f"ERROR: {e}")
        return False


def test_recommend():
    """Test crop recommendation"""
    print("\n" + "="*80)
    print("Testing /crop/recommend endpoint")
    print("="*80)
    
    # Example data for rice
    data = {
        "N": 90,
        "P": 42,
        "K": 43,
        "temperature": 20.87,
        "humidity": 82.0,
        "ph": 6.5,
        "rainfall": 202.93
    }
    
    print(f"\nInput Parameters:")
    print(f"  {json.dumps(data, indent=2)}")
    
    try:
        response = requests.post(f"{BASE_URL}/crop/recommend", json=data)
        print(f"\nStatus Code: {response.status_code}")
        result = response.json()
        print(f"Response: {json.dumps(result, indent=2)}")
        
        if result.get('success'):
            print(f"\n✓ Recommended Crop: {result['recommended_crop']}")
            print(f"✓ Confidence: {result['confidence']:.2%}")
        
        return response.status_code == 200
    except Exception as e:
        print(f"ERROR: {e}")
        return False


def test_recommend_top_k():
    """Test top-k crop recommendations"""
    print("\n" + "="*80)
    print("Testing /crop/recommend/top-k endpoint")
    print("="*80)
    
    data = {
        "N": 40,
        "P": 50,
        "K": 30,
        "temperature": 25.0,
        "humidity": 70.0,
        "ph": 6.0,
        "rainfall": 150.0
    }
    
    print(f"\nInput Parameters:")
    print(f"  {json.dumps(data, indent=2)}")
    
    try:
        response = requests.post(f"{BASE_URL}/crop/recommend/top-k?k=5", json=data)
        print(f"\nStatus Code: {response.status_code}")
        result = response.json()
        
        if result.get('success'):
            print(f"\nTop 5 Crop Recommendations:")
            for rec in result['top_recommendations']:
                print(f"  {rec['rank']}. {rec['crop']:15s} - {rec['percentage']} confidence")
        else:
            print(f"Response: {json.dumps(result, indent=2)}")
        
        return response.status_code == 200
    except Exception as e:
        print(f"ERROR: {e}")
        return False


def test_batch_recommend():
    """Test batch crop recommendation"""
    print("\n" + "="*80)
    print("Testing /crop/recommend/batch endpoint")
    print("="*80)
    
    # Test with 3 different soil/climate conditions
    batch_data = [
        {
            "N": 90, "P": 42, "K": 43,
            "temperature": 20.87, "humidity": 82.0,
            "ph": 6.5, "rainfall": 202.93
        },
        {
            "N": 20, "P": 40, "K": 30,
            "temperature": 25.0, "humidity": 60.0,
            "ph": 7.0, "rainfall": 100.0
        },
        {
            "N": 100, "P": 50, "K": 50,
            "temperature": 18.0, "humidity": 75.0,
            "ph": 6.8, "rainfall": 180.0
        }
    ]
    
    print(f"\nTesting with {len(batch_data)} different conditions...")
    
    try:
        response = requests.post(f"{BASE_URL}/crop/recommend/batch", json=batch_data)
        print(f"Status Code: {response.status_code}")
        result = response.json()
        
        print(f"\nTotal Requests: {result['total_requests']}")
        print(f"Successful: {result['successful']}")
        print(f"Failed: {result['failed']}")
        
        print(f"\nResults:")
        for res in result['results']:
            if res.get('success'):
                print(f"  {res['index'] + 1}. Recommended: {res['recommended_crop']} "
                      f"(confidence: {res['confidence']:.2%})")
            else:
                print(f"  {res['index'] + 1}. Error: {res.get('error')}")
        
        return response.status_code == 200
    except Exception as e:
        print(f"ERROR: {e}")
        return False


def test_backward_compatibility():
    """Test backward compatibility with old endpoint"""
    print("\n" + "="*80)
    print("Testing /recommend-crop endpoint (backward compatibility)")
    print("="*80)
    
    data = {
        "N": 90,
        "P": 42,
        "K": 43,
        "temperature": 20.87,
        "humidity": 82.0,
        "ph": 6.5,
        "rainfall": 202.93
    }
    
    try:
        response = requests.post(f"{BASE_URL}/recommend-crop", json=data)
        print(f"Status Code: {response.status_code}")
        result = response.json()
        print(f"Response: {json.dumps(result, indent=2)}")
        
        if result.get('success'):
            print(f"\n✓ Old endpoint still works!")
            print(f"✓ Recommended Crop: {result['recommended_crop']}")
        
        return response.status_code == 200
    except Exception as e:
        print(f"ERROR: {e}")
        return False


def main():
    """Run all tests"""
    print("\n" + "="*80)
    print("CROP RECOMMENDATION API TEST")
    print("="*80)
    print("\nMake sure the FastAPI server is running at http://localhost:8000")
    print("Run: python run_server.py")
    
    # Test all endpoints
    results = {
        "health": test_health(),
        "features": test_features(),
        "crops": test_crops(),
        "recommend": test_recommend(),
        "recommend_top_k": test_recommend_top_k(),
        "batch_recommend": test_batch_recommend(),
        "backward_compatibility": test_backward_compatibility()
    }
    
    # Summary
    print("\n" + "="*80)
    print("TEST SUMMARY")
    print("="*80)
    for test_name, result in results.items():
        status = "✓ PASSED" if result else "✗ FAILED"
        print(f"{test_name:25s}: {status}")
    
    all_passed = all(results.values())
    if all_passed:
        print("\n✓ All tests passed!")
    else:
        print("\n✗ Some tests failed. Check the output above for details.")
    
    return all_passed


if __name__ == "__main__":
    main()
