"""
Weather-based crop recommendation module
"""
from .service import (
    fetch_weather_by_city,
    fetch_weather_by_coords,
    get_crop_recommendations,
    WeatherError
)

__all__ = [
    "fetch_weather_by_city",
    "fetch_weather_by_coords",
    "get_crop_recommendations",
    "WeatherError"
]
