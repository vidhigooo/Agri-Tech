"""
Configuration settings for the Crop Recommendation System.
"""

import os

# OpenWeatherMap API configuration
# Set your API key as an environment variable or replace the default below.
API_KEY = os.environ.get("OPENWEATHERMAP_API_KEY", "7be95151e31b7c6171285e298e5aa5f9")
BASE_URL = "https://api.openweathermap.org/data/2.5/weather"
GEO_URL = "https://api.openweathermap.org/geo/1.0/direct"

# Path to crop database
CROP_DATABASE_PATH = os.path.join(os.path.dirname(__file__), "crop_database.csv")

# Number of top crops to recommend
TOP_N_CROPS = 3

# Units for API calls ("metric" for Celsius, "imperial" for Fahrenheit)
UNITS = "metric"
