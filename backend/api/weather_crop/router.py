"""
FastAPI router for weather-based crop recommendation endpoints
"""
from fastapi import APIRouter, HTTPException
from typing import Optional

from .schemas import WeatherCropRequest, WeatherCropResponse, WeatherInfo, CropRecommendation
from .service import (
    fetch_weather_by_city,
    fetch_weather_by_coords,
    get_crop_recommendations,
    WeatherError
)

router = APIRouter(
    prefix="/weather-crop",
    tags=["Weather-Based Crop Recommendation"],
    responses={
        404: {"description": "Location not found"},
        500: {"description": "Internal server error"}
    }
)


@router.post("/recommend", response_model=WeatherCropResponse, status_code=200)
async def recommend_crops_by_weather(request: WeatherCropRequest):
    """
    Get crop recommendations based on current weather conditions
    
    Provide either a city name OR coordinates (latitude + longitude).
    The system will:
    1. Fetch current weather data from OpenWeatherMap
    2. Estimate annual rainfall based on location and humidity
    3. Classify the climate region
    4. Score all crops against current conditions
    5. Return top-N recommendations with detailed explanations
    
    **Example requests:**
    
    By city:
    ```json
    {
        "city": "Mumbai,IN",
        "top_n": 3
    }
    ```
    
    By coordinates:
    ```json
    {
        "latitude": 28.61,
        "longitude": 77.23,
        "top_n": 5
    }
    ```
    """
    # Validate input
    if not request.city and (request.latitude is None or request.longitude is None):
        raise HTTPException(
            status_code=400,
            detail="Please provide either 'city' OR both 'latitude' and 'longitude'"
        )
    
    if request.city and (request.latitude is not None or request.longitude is not None):
        raise HTTPException(
            status_code=400,
            detail="Please provide either 'city' OR coordinates, not both"
        )
    
    try:
        # Fetch weather data
        if request.city:
            weather = fetch_weather_by_city(request.city)
        else:
            weather = fetch_weather_by_coords(request.latitude, request.longitude)
        
        # Get crop recommendations
        climate_regions, current_season, recommendations = get_crop_recommendations(
            weather=weather,
            top_n=request.top_n or 3
        )
        
        # Build response
        weather_info = WeatherInfo(
            city=weather.city,
            temperature=weather.temperature,
            feels_like=weather.feels_like,
            humidity=weather.humidity,
            pressure=weather.pressure,
            wind_speed=weather.wind_speed,
            cloudiness=weather.cloudiness,
            condition=weather.condition,
            description=weather.description,
            latitude=weather.latitude,
            longitude=weather.longitude,
            estimated_annual_rainfall_mm=weather.estimated_annual_rainfall_mm()
        )
        
        crop_recommendations = [
            CropRecommendation(
                rank=rec["rank"],
                crop_name=rec["crop"],  # Key is "crop" not "crop_name"
                score=rec["score"],
                reasons=rec["reasons"],
                soil_type=rec["details"].get("soil_type") if "details" in rec else None,
                season=rec["details"].get("season") if "details" in rec else None,
                growth_duration_days=rec["details"].get("growth_duration_days") if "details" in rec else None,
                description=rec["details"].get("description") if "details" in rec else None
            )
            for rec in recommendations
        ]
        
        return WeatherCropResponse(
            success=True,
            weather=weather_info,
            climate_regions=climate_regions,
            current_season=current_season,
            recommendations=crop_recommendations,
            message=f"Found {len(crop_recommendations)} suitable crops for {weather.city}"
        )
        
    except WeatherError as e:
        raise HTTPException(
            status_code=404,
            detail=f"Weather data error: {str(e)}"
        )
    except FileNotFoundError as e:
        raise HTTPException(
            status_code=500,
            detail=f"Crop database not found: {str(e)}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )


@router.get("/health", status_code=200)
async def health_check():
    """
    Health check endpoint for weather-crop recommendation service
    """
    return {
        "status": "healthy",
        "service": "weather-crop-recommendation",
        "message": "Service is operational"
    }
