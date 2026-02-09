"""
Test script for EfficientNetB3 Disease Prediction API

Tests the new /disease/* endpoints
"""
import requests
import json
from pathlib import Path

# API base URL
BASE_URL = "http://localhost:8000"

def test_health():
    """Test the disease prediction health endpoint"""
    print("\n" + "="*80)
    print("Testing /disease/health endpoint")
    print("="*80)
    
    try:
        response = requests.get(f"{BASE_URL}/disease/health")
        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        return response.status_code == 200
    except Exception as e:
        print(f"ERROR: {e}")
        return False


def test_classes():
    """Test the disease classes endpoint"""
    print("\n" + "="*80)
    print("Testing /disease/classes endpoint")
    print("="*80)
    
    try:
        response = requests.get(f"{BASE_URL}/disease/classes")
        print(f"Status Code: {response.status_code}")
        data = response.json()
        print(f"Total Classes: {data.get('total_classes')}")
        print(f"Supported Crops: {data.get('crops')}")
        print(f"\nClasses by Crop:")
        for crop, diseases in data.get('classes_by_crop', {}).items():
            print(f"  {crop}:")
            for disease in diseases:
                print(f"    - {disease}")
        return response.status_code == 200
    except Exception as e:
        print(f"ERROR: {e}")
        return False


def test_predict(image_path):
    """Test the disease prediction endpoint"""
    print("\n" + "="*80)
    print("Testing /disease/predict endpoint")
    print("="*80)
    
    if not Path(image_path).exists():
        print(f"ERROR: Image file not found: {image_path}")
        print("Please provide a valid image path")
        return False
    
    try:
        with open(image_path, 'rb') as f:
            files = {'file': (Path(image_path).name, f, 'image/jpeg')}
            response = requests.post(f"{BASE_URL}/disease/predict", files=files)
        
        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        return response.status_code == 200
    except Exception as e:
        print(f"ERROR: {e}")
        return False


def test_predict_simple(image_path):
    """Test the simplified disease prediction endpoint"""
    print("\n" + "="*80)
    print("Testing /disease/predict/simple endpoint")
    print("="*80)
    
    if not Path(image_path).exists():
        print(f"ERROR: Image file not found: {image_path}")
        print("Please provide a valid image path")
        return False
    
    try:
        with open(image_path, 'rb') as f:
            files = {'file': (Path(image_path).name, f, 'image/jpeg')}
            response = requests.post(f"{BASE_URL}/disease/predict/simple", files=files)
        
        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        return response.status_code == 200
    except Exception as e:
        print(f"ERROR: {e}")
        return False


def main():
    """Run all tests"""
    print("\n" + "="*80)
    print("EFFICIENTNETB3 DISEASE PREDICTION API TEST")
    print("="*80)
    print("\nMake sure the FastAPI server is running at http://localhost:8000")
    print("Run: python run_server.py")
    
    # Test basic endpoints
    results = {
        "health": test_health(),
        "classes": test_classes()
    }
    
    # Ask for image path for prediction tests
    print("\n" + "="*80)
    print("PREDICTION TESTS")
    print("="*80)
    print("\nTo test prediction endpoints, provide a plant image path.")
    print("Example: ML/Notebooks/test_images/tomato_leaf.jpg")
    image_path = input("\nEnter image path (or press Enter to skip): ").strip()
    
    if image_path:
        results["predict"] = test_predict(image_path)
        results["predict_simple"] = test_predict_simple(image_path)
    else:
        print("Skipping prediction tests")
    
    # Summary
    print("\n" + "="*80)
    print("TEST SUMMARY")
    print("="*80)
    for test_name, result in results.items():
        status = "✓ PASSED" if result else "✗ FAILED"
        print(f"{test_name:20s}: {status}")
    
    all_passed = all(results.values())
    if all_passed:
        print("\n✓ All tests passed!")
    else:
        print("\n✗ Some tests failed. Check the output above for details.")
    
    return all_passed


if __name__ == "__main__":
    main()
