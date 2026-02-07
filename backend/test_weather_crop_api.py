"""
Test script for weather-based crop recommendation API

Tests both city-based and coordinate-based recommendations.
"""
import requests
import json

BASE_URL = "http://localhost:8000"

def test_health():
    """Test the health check endpoint"""
    print("=" * 80)
    print("Testing Weather-Crop Health Check")
    print("=" * 80)
    
    response = requests.get(f"{BASE_URL}/weather-crop/health")
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    print()


def test_city_recommendation():
    """Test crop recommendation by city"""
    print("=" * 80)
    print("Testing Crop Recommendation by City (Mumbai)")
    print("=" * 80)
    
    payload = {
        "city": "Mumbai,IN",
        "top_n": 3
    }
    
    response = requests.post(
        f"{BASE_URL}/weather-crop/recommend",
        json=payload
    )
    
    print(f"Status Code: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"\nSuccess: {data['success']}")
        print(f"Message: {data['message']}")
        
        # Weather info
        weather = data['weather']
        print(f"\n--- Weather Information ---")
        print(f"City: {weather['city']}")
        print(f"Temperature: {weather['temperature']}°C (feels like {weather['feels_like']}°C)")
        print(f"Humidity: {weather['humidity']}%")
        print(f"Rainfall: {weather['cloudiness']}% cloudiness")
        print(f"Est. Annual Rainfall: {weather['estimated_annual_rainfall_mm']} mm")
        print(f"Coordinates: ({weather['latitude']}, {weather['longitude']})")
        
        # Climate info
        print(f"\n--- Climate Classification ---")
        print(f"Regions: {', '.join(data['climate_regions'])}")
        print(f"Current Season: {data['current_season']}")
        
        # Recommendations
        print(f"\n--- Top {len(data['recommendations'])} Crop Recommendations ---")
        for rec in data['recommendations']:
            print(f"\n{rec['rank']}. {rec['crop_name']} (Score: {rec['score']:.1f}/100)")
            print(f"   Season: {rec['season']}")
            print(f"   Soil: {rec['soil_type']}")
            print(f"   Growth Duration: {rec['growth_duration_days']} days")
            print(f"   Reasons:")
            for reason in rec['reasons']:
                print(f"   - {reason}")
    else:
        print(f"Error: {response.text}")
    
    print()


def test_coords_recommendation():
    """Test crop recommendation by coordinates"""
    print("=" * 80)
    print("Testing Crop Recommendation by Coordinates (Delhi)")
    print("=" * 80)
    
    payload = {
        "latitude": 28.61,
        "longitude": 77.23,
        "top_n": 5
    }
    
    response = requests.post(
        f"{BASE_URL}/weather-crop/recommend",
        json=payload
    )
    
    print(f"Status Code: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"\nSuccess: {data['success']}")
        print(f"Location: {data['weather']['city']}")
        print(f"Temperature: {data['weather']['temperature']}°C")
        print(f"Climate Regions: {', '.join(data['climate_regions'])}")
        print(f"Season: {data['current_season']}")
        
        print(f"\n--- Top {len(data['recommendations'])} Crops ---")
        for rec in data['recommendations']:
            print(f"{rec['rank']}. {rec['crop_name']} - Score: {rec['score']:.1f}")
    else:
        print(f"Error: {response.text}")
    
    print()


def test_invalid_request():
    """Test error handling"""
    print("=" * 80)
    print("Testing Invalid Request (no location provided)")
    print("=" * 80)
    
    payload = {
        "top_n": 3
    }
    
    response = requests.post(
        f"{BASE_URL}/weather-crop/recommend",
        json=payload
    )
    
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    print()


if __name__ == "__main__":
    print("\n" + "=" * 80)
    print("WEATHER-BASED CROP RECOMMENDATION API TEST")
    print("=" * 80 + "\n")
    
    try:
        # Test health check
        test_health()
        
        # Test city-based recommendation
        test_city_recommendation()
        
        # Test coordinate-based recommendation
        test_coords_recommendation()
        
        # Test error handling
        test_invalid_request()
        
        print("=" * 80)
        print("ALL TESTS COMPLETED")
        print("=" * 80)
        
    except requests.exceptions.ConnectionError:
        print("ERROR: Could not connect to the server.")
        print("Please make sure the server is running at http://localhost:8000")
    except Exception as e:
        print(f"ERROR: {e}")
