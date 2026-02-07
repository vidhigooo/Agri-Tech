# Weather-Based Crop Recommendation API

## Overview

The Weather-Based Crop Recommendation API provides intelligent crop suggestions based on real-time weather data from OpenWeatherMap. The system analyzes current weather conditions, estimates annual rainfall patterns, classifies climate regions, and recommends the most suitable crops for the location.

## Features

- **Real-time Weather Integration**: Fetches current weather data using OpenWeatherMap API
- **Smart Rainfall Estimation**: Estimates annual rainfall based on latitude, humidity, cloudiness, and current precipitation
- **Climate Classification**: Automatically identifies climate zones (tropical, subtropical, temperate, arid, mediterranean, subarctic)
- **Season Detection**: Determines current agricultural season (kharif, rabi, zaid) based on location and time
- **Comprehensive Crop Database**: Includes 35+ crops with detailed requirements
- **Intelligent Scoring**: Multi-factor scoring system considering temperature, humidity, rainfall, region, and season
- **Detailed Explanations**: Provides clear reasons for each recommendation

## Endpoints

### POST `/weather-crop/recommend`

Get crop recommendations based on current weather conditions.

**Request Body:**

You can provide either a city name OR coordinates:

```json
{
  "city": "Mumbai,IN",
  "top_n": 3
}
```

OR

```json
{
  "latitude": 28.61,
  "longitude": 77.23,
  "top_n": 5
}
```

**Parameters:**

- `city` (string, optional): City name with optional country code (e.g., "Mumbai,IN", "London,GB")
- `latitude` (float, optional): Latitude coordinate (-90 to 90)
- `longitude` (float, optional): Longitude coordinate (-180 to 180)
- `top_n` (integer, optional): Number of crops to recommend (1-10, default: 3)

**Response (200 OK):**

```json
{
  "success": true,
  "weather": {
    "city": "Mumbai",
    "temperature": 28.5,
    "feels_like": 30.2,
    "humidity": 75,
    "pressure": 1012,
    "wind_speed": 3.5,
    "cloudiness": 40,
    "condition": "Clouds",
    "description": "scattered clouds",
    "latitude": 19.07,
    "longitude": 72.88,
    "estimated_annual_rainfall_mm": 2200.0
  },
  "climate_regions": ["tropical", "subtropical"],
  "current_season": "rabi",
  "recommendations": [
    {
      "rank": 1,
      "crop_name": "Rice",
      "score": 85.5,
      "reasons": [
        "Temperature (28.5°C) is optimal for this crop",
        "Humidity (75%) is within ideal range",
        "Estimated rainfall (~2200 mm/year) is suitable",
        "Climate region matches: tropical, subtropical",
        "Season: Can be grown year-round"
      ],
      "soil_type": "clayey, loamy",
      "season": "kharif",
      "growth_duration_days": 120,
      "description": "Staple grain crop requiring warm temperatures and high moisture"
    },
    {
      "rank": 2,
      "crop_name": "Sugarcane",
      "score": 82.3,
      "reasons": [
        "Temperature (28.5°C) is within acceptable range",
        "High humidity (75%) favors this crop",
        "Abundant rainfall (~2200 mm/year) is ideal"
      ],
      "soil_type": "loamy, clayey",
      "season": "annual",
      "growth_duration_days": 365,
      "description": "Tropical perennial grass harvested for sugar production"
    }
  ],
  "message": "Found 2 suitable crops for Mumbai"
}
```

**Error Responses:**

- `400 Bad Request`: Invalid input (missing or conflicting parameters)

  ```json
  {
    "detail": "Please provide either 'city' OR both 'latitude' and 'longitude'"
  }
  ```

- `404 Not Found`: Location not found or weather data unavailable

  ```json
  {
    "detail": "Weather data error: Location not found. Please check the city name or coordinates."
  }
  ```

- `500 Internal Server Error`: Server error or API issues
  ```json
  {
    "detail": "Internal server error: ..."
  }
  ```

### GET `/weather-crop/health`

Health check endpoint for the weather-crop service.

**Response (200 OK):**

```json
{
  "status": "healthy",
  "service": "weather-crop-recommendation",
  "message": "Service is operational"
}
```

## How It Works

### 1. Weather Data Collection

The system fetches real-time weather data from OpenWeatherMap, including:

- Current temperature
- Humidity levels
- Atmospheric pressure
- Wind speed
- Cloudiness
- Current precipitation

### 2. Annual Rainfall Estimation

Since current weather APIs only provide instantaneous rainfall, the system estimates annual rainfall using:

- **Latitude band**: Different climate zones have different baseline rainfall
- **Current humidity**: High humidity indicates wetter climate
- **Current rain rate**: Active rainfall boosts the estimate
- **Cloudiness**: Overcast conditions suggest higher rainfall region

**Rainfall Table by Latitude:**

- Equatorial (0-10°): 800-2200 mm
- Tropical (10-23.5°): 600-2000 mm
- Subtropical (23.5-35°): 300-1200 mm
- Temperate (35-50°): 400-1000 mm
- Subarctic (50-66°): 250-700 mm
- Polar (66-90°): 100-400 mm

### 3. Climate Classification

The system classifies the location into climate regions:

- **Tropical**: Warm year-round, high rainfall
- **Subtropical**: Warm with distinct seasons
- **Temperate**: Moderate climate with seasonal variation
- **Arid**: Low rainfall and humidity
- **Mediterranean**: Hot dry summers, mild wet winters
- **Subarctic**: Cold with short growing season

### 4. Crop Scoring

Each crop is scored (0-100) based on multiple factors:

**Scoring Weights:**

- Temperature match: 30%
- Humidity match: 15%
- Rainfall match: 15%
- Region match: 25%
- Season match: 15%

**Scoring Logic:**

- **Perfect match**: Full points when conditions are within ideal range
- **Partial match**: Reduced points for acceptable but suboptimal conditions
- **Poor match**: Low/zero points when conditions are unsuitable

### 5. Season Detection

Agricultural seasons are determined based on:

- **Kharif** (Monsoon): June-October (Northern), Dec-March (Southern)
- **Rabi** (Winter): November-March (Northern), April-September (Southern)
- **Zaid** (Summer): April-May (Northern), October-November (Southern)

## Crop Database

The system includes 35+ crops with detailed information:

**Categories:**

- **Cereals**: Rice, Wheat, Maize, Barley, Sorghum, Millet
- **Cash Crops**: Cotton, Sugarcane, Jute, Rubber
- **Oilseeds**: Soybean, Groundnut, Sunflower, Mustard
- **Pulses**: Chickpea, Lentil
- **Vegetables**: Potato, Tomato, Onion, Cabbage, Carrot, Pepper
- **Fruits**: Banana, Mango, Watermelon, Apple, Strawberry, Grape
- **Plantation**: Tea, Coffee, Coconut, Cacao, Olive

**Each crop includes:**

- Temperature range (min/max in °C)
- Rainfall requirements (min/max in mm/year)
- Humidity range (min/max in %)
- Suitable regions
- Soil type preferences
- Planting season
- Growth duration (days)
- Description

## Usage Examples

### Example 1: City-based Recommendation

```python
import requests

response = requests.post(
    "http://localhost:8000/weather-crop/recommend",
    json={
        "city": "Bangalore,IN",
        "top_n": 3
    }
)

data = response.json()
print(f"Location: {data['weather']['city']}")
print(f"Temperature: {data['weather']['temperature']}°C")
print(f"Climate: {', '.join(data['climate_regions'])}")
print(f"\nTop Recommendations:")
for rec in data['recommendations']:
    print(f"{rec['rank']}. {rec['crop_name']} (Score: {rec['score']:.1f})")
```

### Example 2: Coordinate-based Recommendation

```python
import requests

response = requests.post(
    "http://localhost:8000/weather-crop/recommend",
    json={
        "latitude": 23.0225,
        "longitude": 72.5714,
        "top_n": 5
    }
)

data = response.json()
for rec in data['recommendations']:
    print(f"\n{rec['crop_name']}:")
    print(f"  Score: {rec['score']:.1f}/100")
    print(f"  Season: {rec['season']}")
    print(f"  Reasons:")
    for reason in rec['reasons']:
        print(f"    - {reason}")
```

### Example 3: Using cURL

```bash
# By city
curl -X POST "http://localhost:8000/weather-crop/recommend" \
  -H "Content-Type: application/json" \
  -d '{
    "city": "Pune,IN",
    "top_n": 3
  }'

# By coordinates
curl -X POST "http://localhost:8000/weather-crop/recommend" \
  -H "Content-Type: application/json" \
  -d '{
    "latitude": 18.5204,
    "longitude": 73.8567,
    "top_n": 4
  }'
```

## Configuration

The system uses OpenWeatherMap API. Make sure your API key is configured in `config.py`:

```python
API_KEY = os.environ.get("OPENWEATHERMAP_API_KEY", "your_api_key_here")
```

You can either:

1. Set the environment variable: `export OPENWEATHERMAP_API_KEY="your_key"`
2. Edit `config.py` directly with your API key

Get a free API key at: https://openweathermap.org/appid

## Testing

Run the test script to verify the integration:

```bash
cd backend
python test_weather_crop_api.py
```

This will test:

- Health check endpoint
- City-based recommendations
- Coordinate-based recommendations
- Error handling

## API Documentation

When the server is running, visit:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

These provide interactive API documentation where you can test the endpoints directly in your browser.

## Limitations

1. **Rainfall Estimation**: Annual rainfall is estimated, not measured. For precise recommendations, consult local agricultural services.
2. **API Rate Limits**: OpenWeatherMap free tier has rate limits (60 calls/minute).
3. **Current Conditions**: Recommendations are based on current weather, which may not represent long-term climate patterns.
4. **Soil Testing**: The system doesn't account for actual soil composition. Soil testing is recommended before planting.

## Future Enhancements

- Integration with soil testing data
- Historical weather pattern analysis
- Crop price and market demand data
- Pest and disease risk assessment
- Water availability and irrigation recommendations
- Multi-season crop rotation planning
