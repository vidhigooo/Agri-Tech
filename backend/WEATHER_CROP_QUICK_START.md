# Weather-Based Crop Recommendation - Quick Start Guide

## Setup

### 1. Install Dependencies

All required dependencies are already in `requirements.txt`. If you haven't installed them yet:

```bash
cd backend
pip install -r requirements.txt
```

### 2. Configure OpenWeatherMap API Key

You need an API key from OpenWeatherMap (free tier is sufficient).

**Option A: Environment Variable (Recommended)**

```bash
# Windows (PowerShell)
$env:OPENWEATHERMAP_API_KEY="your_api_key_here"

# Windows (CMD)
set OPENWEATHERMAP_API_KEY=your_api_key_here

# Linux/Mac
export OPENWEATHERMAP_API_KEY="your_api_key_here"
```

**Option B: Edit config.py**
Edit `backend/config.py` and replace the API key:

```python
API_KEY = "your_api_key_here"
```

**Get a free API key:**

1. Go to https://openweathermap.org/appid
2. Sign up for a free account
3. Get your API key from the dashboard

### 3. Verify Files

Ensure these files exist in the backend directory:

- `weather.py` ✓
- `regions.py` ✓
- `crops.py` ✓
- `recommender.py` ✓
- `config.py` ✓
- `crop_database.csv` ✓

## Usage

### 1. Start the Server

```bash
cd backend
python run_server.py
```

The server will start at `http://localhost:8000`

### 2. Test the API

**Option A: Run the test script**

```bash
python test_weather_crop_api.py
```

**Option B: Use the interactive API docs**
Open your browser and go to:

- http://localhost:8000/docs (Swagger UI)
- Try the `/weather-crop/recommend` endpoint

**Option C: Use curl**

```bash
# Test with city name
curl -X POST "http://localhost:8000/weather-crop/recommend" \
  -H "Content-Type: application/json" \
  -d "{\"city\": \"Mumbai,IN\", \"top_n\": 3}"

# Test with coordinates
curl -X POST "http://localhost:8000/weather-crop/recommend" \
  -H "Content-Type: application/json" \
  -d "{\"latitude\": 28.61, \"longitude\": 77.23, \"top_n\": 5}"
```

## API Endpoints

### POST /weather-crop/recommend

Get crop recommendations based on weather.

**Request (by city):**

```json
{
  "city": "Mumbai,IN",
  "top_n": 3
}
```

**Request (by coordinates):**

```json
{
  "latitude": 19.07,
  "longitude": 72.88,
  "top_n": 3
}
```

**Response:**

```json
{
  "success": true,
  "weather": {
    "city": "Mumbai",
    "temperature": 28.5,
    "humidity": 75,
    "estimated_annual_rainfall_mm": 2200.0,
    ...
  },
  "climate_regions": ["tropical"],
  "current_season": "rabi",
  "recommendations": [
    {
      "rank": 1,
      "crop_name": "Rice",
      "score": 85.5,
      "reasons": ["Temperature optimal", "Humidity ideal", ...],
      "soil_type": "clayey, loamy",
      "season": "kharif",
      "growth_duration_days": 120
    }
  ]
}
```

### GET /weather-crop/health

Health check endpoint.

**Response:**

```json
{
  "status": "healthy",
  "service": "weather-crop-recommendation"
}
```

## Example Usage in Python

```python
import requests

# Get recommendations for Mumbai
response = requests.post(
    "http://localhost:8000/weather-crop/recommend",
    json={"city": "Mumbai,IN", "top_n": 5}
)

data = response.json()

# Display weather
weather = data['weather']
print(f"Location: {weather['city']}")
print(f"Temperature: {weather['temperature']}°C")
print(f"Humidity: {weather['humidity']}%")
print(f"Climate: {', '.join(data['climate_regions'])}")

# Display recommendations
print(f"\nTop {len(data['recommendations'])} Crops:")
for rec in data['recommendations']:
    print(f"\n{rec['rank']}. {rec['crop_name']} - Score: {rec['score']:.1f}/100")
    print(f"   Season: {rec['season']}")
    print(f"   Soil: {rec['soil_type']}")
    print(f"   Reasons:")
    for reason in rec['reasons']:
        print(f"   • {reason}")
```

## Example Cities

Try these Indian cities:

- `Mumbai,IN` - Coastal tropical
- `Delhi,IN` - Subtropical inland
- `Bangalore,IN` - Mild temperate
- `Pune,IN` - Semi-arid
- `Kolkata,IN` - Humid subtropical
- `Chennai,IN` - Tropical coastal
- `Jaipur,IN` - Semi-arid
- `Hyderabad,IN` - Semi-arid

Or use coordinates:

- Mumbai: (19.07, 72.88)
- Delhi: (28.61, 77.23)
- Bangalore: (12.97, 77.59)

## Troubleshooting

### Error: "Invalid API key"

- Check your OpenWeatherMap API key is correct
- Make sure it's activated (can take a few hours after signup)
- Verify it's set in environment variable or config.py

### Error: "Location not found"

- Check city name spelling
- Try adding country code: "Mumbai,IN" instead of "Mumbai"
- Try using coordinates instead

### Error: "Crop database not found"

- Make sure `crop_database.csv` exists in the backend directory
- Check file permissions

### Server won't start

- Make sure port 8000 is not already in use
- Check all dependencies are installed: `pip install -r requirements.txt`
- Verify all Python files (weather.py, crops.py, etc.) are in backend directory

## Integration with Frontend

### React Native Example

```typescript
// In your React Native app
const getWeatherCropRecommendations = async (city: string) => {
  try {
    const response = await fetch(
      "http://localhost:8000/weather-crop/recommend",
      {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          city: city,
          top_n: 5,
        }),
      },
    );

    const data = await response.json();

    if (data.success) {
      console.log("Weather:", data.weather);
      console.log("Recommendations:", data.recommendations);
      return data;
    }
  } catch (error) {
    console.error("Error fetching recommendations:", error);
  }
};

// Use with user's location
const getRecommendationsByLocation = async (lat: number, lon: number) => {
  const response = await fetch("http://localhost:8000/weather-crop/recommend", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      latitude: lat,
      longitude: lon,
      top_n: 3,
    }),
  });

  return await response.json();
};
```

## Features

✅ Real-time weather data from OpenWeatherMap  
✅ Intelligent rainfall estimation  
✅ Climate zone classification  
✅ Season-aware recommendations  
✅ 35+ crops in database  
✅ Multi-factor scoring system  
✅ Detailed explanations for each recommendation  
✅ Support for both city names and coordinates

## Next Steps

1. ✅ Integration complete
2. 📝 Read full documentation: `WEATHER_CROP_API.md`
3. 🧪 Run tests: `python test_weather_crop_api.py`
4. 🌐 Integrate with your frontend
5. 🚀 Deploy to production

For detailed API documentation, see `WEATHER_CROP_API.md`
