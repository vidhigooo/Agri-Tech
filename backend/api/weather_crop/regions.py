"""
Region classifier – determines the geographical/climatic region
based on latitude, temperature, humidity, and estimated rainfall.
"""

from typing import List


# Latitude-based climate band boundaries (approximate)
_TROPICAL_LAT = 23.5         # Tropics of Cancer / Capricorn
_SUBTROPICAL_LAT = 35.0
_TEMPERATE_LAT = 55.0
# Above 55° → subarctic / polar


def classify_region(
    latitude: float,
    temperature: float,
    humidity: float,
    rainfall_est_mm: float,
) -> List[str]:
    """
    Return a list of likely climatic region tags for the location.

    Possible tags: tropical, subtropical, temperate, arid,
                   mediterranean, subarctic
    """
    abs_lat = abs(latitude)
    regions: List[str] = []

    # ---- Primary band based on latitude ----
    if abs_lat <= _TROPICAL_LAT:
        regions.append("tropical")
    elif abs_lat <= _SUBTROPICAL_LAT:
        regions.append("subtropical")
    elif abs_lat <= _TEMPERATE_LAT:
        regions.append("temperate")
    else:
        regions.append("subarctic")

    # ---- Secondary refinements ----
    # Arid: low humidity AND low estimated rainfall
    if humidity < 35 and rainfall_est_mm < 400:
        regions.append("arid")

    # Mediterranean: moderate temp, low-medium humidity, mid-latitudes
    if 10 <= temperature <= 28 and 30 <= humidity <= 55 and abs_lat > 30:
        if "arid" not in regions:
            regions.append("mediterranean")

    # A subtropical location with very high humidity behaves tropically
    if "subtropical" in regions and humidity >= 75 and temperature >= 25:
        if "tropical" not in regions:
            regions.append("tropical")

    return regions


def region_description(regions: List[str]) -> str:
    """Return a readable description of the region classification."""
    return ", ".join(r.capitalize() for r in regions)
