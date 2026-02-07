"""
Pydantic schemas for weather-based crop recommendation
"""
from typing import List, Optional
from pydantic import BaseModel, Field


class WeatherCropRequest(BaseModel):
    """Request for weather-based crop recommendation"""
    city: Optional[str] = Field(None, description="City name (e.g., 'Mumbai,IN', 'London,GB')")
    latitude: Optional[float] = Field(None, description="Latitude coordinate", ge=-90, le=90)
    longitude: Optional[float] = Field(None, description="Longitude coordinate", ge=-180, le=180)
    top_n: Optional[int] = Field(3, description="Number of crops to recommend", ge=1, le=10)

    class Config:
        json_schema_extra = {
            "example": {
                "city": "Mumbai,IN",
                "top_n": 3
            }
        }


class WeatherInfo(BaseModel):
    """Current weather information"""
    city: str = Field(..., description="City name")
    temperature: float = Field(..., description="Temperature in Celsius")
    feels_like: float = Field(..., description="Feels like temperature in Celsius")
    humidity: int = Field(..., description="Humidity percentage")
    pressure: int = Field(..., description="Atmospheric pressure in hPa")
    wind_speed: float = Field(..., description="Wind speed in m/s")
    cloudiness: int = Field(..., description="Cloudiness percentage")
    condition: str = Field(..., description="Weather condition (e.g., Clear, Rain)")
    description: str = Field(..., description="Detailed weather description")
    latitude: float = Field(..., description="Latitude")
    longitude: float = Field(..., description="Longitude")
    estimated_annual_rainfall_mm: float = Field(..., description="Estimated annual rainfall in mm")


class CropRecommendation(BaseModel):
    """Single crop recommendation"""
    rank: int = Field(..., description="Recommendation rank (1 is best)")
    crop_name: str = Field(..., description="Name of the crop")
    score: float = Field(..., description="Suitability score (0-100)")
    reasons: List[str] = Field(..., description="List of reasons for recommendation")
    soil_type: Optional[str] = Field(None, description="Suitable soil type")
    season: Optional[str] = Field(None, description="Planting season")
    growth_duration_days: Optional[int] = Field(None, description="Growth duration in days")
    description: Optional[str] = Field(None, description="Crop description")


class WeatherCropResponse(BaseModel):
    """Response with weather-based crop recommendations"""
    success: bool = Field(..., description="Whether the request was successful")
    weather: WeatherInfo = Field(..., description="Current weather information")
    climate_regions: List[str] = Field(..., description="Classified climate regions")
    current_season: str = Field(..., description="Current agricultural season")
    recommendations: List[CropRecommendation] = Field(..., description="List of crop recommendations")
    message: Optional[str] = Field(None, description="Additional message or info")

    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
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
                    "estimated_annual_rainfall_mm": 2200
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
                            "Estimated rainfall (~2200 mm/year) is suitable"
                        ],
                        "soil_type": "clayey, loamy",
                        "season": "kharif",
                        "growth_duration_days": 120,
                        "description": "Staple grain crop requiring warm temperatures and high moisture"
                    }
                ],
                "message": "Recommendations based on current weather conditions"
            }
        }
