"""
Service layer for weather-based crop recommendation
Integrates weather fetching, region classification, and crop recommendation
"""
import os
from typing import List, Dict, Any, Tuple

# Import from the current directory (api/weather_crop/)
from .weather import fetch_weather_by_city as _fetch_city, fetch_weather_by_coords as _fetch_coords, WeatherData, WeatherError
from .regions import classify_region, region_description
from .recommender import recommend_crops, _get_current_season
from .crops import load_crop_database

# Cache the crop database to avoid reloading it on every request
_crop_db_cache = None


def _get_crop_db():
    """Get the crop database (cached)"""
    global _crop_db_cache
    if _crop_db_cache is None:
        # Load from the current directory
        db_path = os.path.join(os.path.dirname(__file__), "crop_database.csv")
        _crop_db_cache = load_crop_database(db_path)
    return _crop_db_cache


def fetch_weather_by_city(city: str) -> WeatherData:
    """
    Fetch weather data for a city name
    
    Args:
        city: City name (e.g., 'Mumbai,IN', 'London,GB')
        
    Returns:
        WeatherData object
        
    Raises:
        WeatherError: If weather fetch fails
    """
    return _fetch_city(city)


def fetch_weather_by_coords(lat: float, lon: float) -> WeatherData:
    """
    Fetch weather data for coordinates
    
    Args:
        lat: Latitude
        lon: Longitude
        
    Returns:
        WeatherData object
        
    Raises:
        WeatherError: If weather fetch fails
    """
    return _fetch_coords(lat, lon)


def get_crop_recommendations(
    weather: WeatherData,
    top_n: int = 3
) -> Tuple[List[str], str, List[Dict[str, Any]]]:
    """
    Get crop recommendations based on weather data
    
    Args:
        weather: WeatherData object
        top_n: Number of top recommendations to return
        
    Returns:
        Tuple of (climate_regions, current_season, recommendations)
        - climate_regions: List of climate region tags
        - current_season: Current agricultural season
        - recommendations: List of crop recommendation dicts
    """
    # Estimate annual rainfall
    est_rain = weather.estimated_annual_rainfall_mm()
    
    # Classify climatic region
    location_regions = classify_region(
        latitude=weather.latitude,
        temperature=weather.temperature,
        humidity=weather.humidity,
        rainfall_est_mm=est_rain,
    )
    
    # Current month & season
    month = weather.current_month()
    current_season = _get_current_season(month, weather.latitude)
    
    # Load crop database
    crop_df = _get_crop_db()
    
    # Get recommendations
    recommendations = recommend_crops(
        temperature=weather.temperature,
        humidity=weather.humidity,
        est_annual_rainfall_mm=est_rain,
        location_regions=location_regions,
        crop_df=crop_df,
        current_month=month,
        latitude=weather.latitude,
        top_n=top_n,
    )
    
    return location_regions, current_season, recommendations
