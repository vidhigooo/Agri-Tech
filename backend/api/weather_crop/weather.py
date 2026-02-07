"""
Weather module - Handles fetching and parsing weather data from OpenWeatherMap API.
"""

import requests
import json
from datetime import datetime
from typing import Optional

from config import API_KEY, BASE_URL, GEO_URL, UNITS


class WeatherError(Exception):
    """Custom exception for weather-related errors."""
    pass


# ──────────────────────────────────────────────────────────────────────
#  Historical average annual rainfall by latitude band + humidity.
#  Used as a sensible fallback because the current-weather API only
#  reports *current* rain, which is 0 most of the time.
# ──────────────────────────────────────────────────────────────────────
_RAINFALL_TABLE = [
    # (max_abs_lat, low_hum_mm, high_hum_mm)  — linear interpolation
    (10,   800,  2200),   # Equatorial
    (23.5, 600,  2000),   # Tropical
    (35,   300,  1200),   # Subtropical
    (50,   400,  1000),   # Temperate
    (66,   250,   700),   # Subarctic
    (90,   100,   400),   # Polar
]


def _estimate_annual_rainfall(latitude: float, humidity: float,
                               rain_1h: float, cloudiness: float) -> float:
    """
    Estimate annual rainfall using a combination of:
      1. Latitude band (climate zone baseline)
      2. Current humidity (scales within the band)
      3. Current rain rate (boost if actively raining)
      4. Cloudiness (mild boost for overcast skies)

    Returns estimated annual rainfall in mm.
    """
    abs_lat = abs(latitude)

    # Find the matching latitude band
    lo_mm, hi_mm = 500, 1000  # defaults
    for max_lat, low, high in _RAINFALL_TABLE:
        if abs_lat <= max_lat:
            lo_mm, hi_mm = low, high
            break

    # Interpolate by humidity (0-100 → lo_mm to hi_mm)
    hum_ratio = max(0.0, min(humidity / 100.0, 1.0))
    base_est = lo_mm + (hi_mm - lo_mm) * hum_ratio

    # Boost if it is currently raining (indicates rainy season)
    if rain_1h > 0:
        rain_boost = min(rain_1h * 120, 500)  # up to +500 mm
        base_est += rain_boost

    # Mild boost for high cloudiness (suggests wetter climate)
    if cloudiness > 60:
        base_est *= 1.0 + (cloudiness - 60) / 200.0  # up to +20 %

    return round(base_est, 0)


class WeatherData:
    """
    Container for parsed weather information.
    """

    def __init__(self, raw_data: dict):
        self.raw = raw_data
        self._parse()

    def _parse(self):
        """Extract relevant fields from the raw API response."""
        try:
            main = self.raw["main"]
            self.temperature = main["temp"]              # °C
            self.feels_like = main["feels_like"]
            self.temp_min = main["temp_min"]
            self.temp_max = main["temp_max"]
            self.humidity = main["humidity"]              # %
            self.pressure = main["pressure"]              # hPa

            wind = self.raw.get("wind", {})
            self.wind_speed = wind.get("speed", 0)        # m/s

            clouds = self.raw.get("clouds", {})
            self.cloudiness = clouds.get("all", 0)        # %

            # Rainfall in last 1 h / 3 h (may be absent if no rain)
            rain = self.raw.get("rain", {})
            self.rain_1h = rain.get("1h", 0)              # mm
            self.rain_3h = rain.get("3h", 0)              # mm

            snow = self.raw.get("snow", {})
            self.snow_1h = snow.get("1h", 0)
            self.snow_3h = snow.get("3h", 0)

            # Location metadata
            self.city = self.raw.get("name", "Unknown")
            coord = self.raw.get("coord", {})
            self.latitude = coord.get("lat", 0)
            self.longitude = coord.get("lon", 0)

            # Timezone offset (seconds from UTC)
            self.timezone_offset = self.raw.get("timezone", 0)

            # Weather description
            weather_list = self.raw.get("weather", [{}])
            self.condition = weather_list[0].get("main", "Unknown")
            self.description = weather_list[0].get("description", "")

        except KeyError as e:
            raise WeatherError(f"Incomplete weather data – missing field: {e}")

    def estimated_annual_rainfall_mm(self) -> float:
        """
        Estimate annual rainfall using latitude, humidity, current rain,
        and cloudiness.
        """
        return _estimate_annual_rainfall(
            self.latitude, self.humidity,
            self.rain_1h, self.cloudiness,
        )

    def current_month(self) -> int:
        """Return the current month (1-12)."""
        return datetime.utcnow().month

    def summary(self) -> str:
        """Return a human-readable weather summary."""
        lines = [
            f"  Location      : {self.city}  ({self.latitude:.2f}°, {self.longitude:.2f}°)",
            f"  Temperature   : {self.temperature:.1f} °C  (feels like {self.feels_like:.1f} °C)",
            f"  Temp Range    : {self.temp_min:.1f} – {self.temp_max:.1f} °C",
            f"  Humidity      : {self.humidity} %",
            f"  Wind          : {self.wind_speed} m/s",
            f"  Cloudiness    : {self.cloudiness} %",
            f"  Rainfall (1h) : {self.rain_1h} mm",
            f"  Condition     : {self.condition} – {self.description}",
            f"  Est. Annual Rain : ~{self.estimated_annual_rainfall_mm():.0f} mm",
        ]
        return "\n".join(lines)


def _validate_api_key():
    """Check that an API key has been configured."""
    if not API_KEY or API_KEY == "YOUR_API_KEY_HERE":
        raise WeatherError(
            "OpenWeatherMap API key not set.\n"
            "Set the OPENWEATHERMAP_API_KEY environment variable or "
            "edit config.py with your key.\n"
            "Get a free key at https://openweathermap.org/appid"
        )


def fetch_weather_by_city(city: str) -> WeatherData:
    """Fetch current weather for a city name (e.g., 'London', 'Mumbai,IN')."""
    _validate_api_key()
    params = {"q": city, "appid": API_KEY, "units": UNITS}
    return _make_request(params)


def fetch_weather_by_coords(lat: float, lon: float) -> WeatherData:
    """Fetch current weather for geographic coordinates."""
    _validate_api_key()
    params = {"lat": lat, "lon": lon, "appid": API_KEY, "units": UNITS}
    return _make_request(params)


def _make_request(params: dict) -> WeatherData:
    """Send request to OpenWeatherMap and return parsed WeatherData."""
    try:
        response = requests.get(BASE_URL, params=params, timeout=10)
    except requests.ConnectionError:
        raise WeatherError("Network error – unable to reach OpenWeatherMap API.")
    except requests.Timeout:
        raise WeatherError("Request timed out – please try again later.")
    except requests.RequestException as e:
        raise WeatherError(f"HTTP request failed: {e}")

    if response.status_code == 401:
        raise WeatherError("Invalid API key. Check your OpenWeatherMap API key.")
    if response.status_code == 404:
        raise WeatherError("Location not found. Please check the city name or coordinates.")
    if response.status_code != 200:
        raise WeatherError(
            f"API returned status {response.status_code}: "
            f"{response.json().get('message', 'Unknown error')}"
        )

    try:
        data = response.json()
    except json.JSONDecodeError:
        raise WeatherError("Failed to parse API response as JSON.")

    return WeatherData(data)
