"""
Crop Recommendation System – Main entry point.

Usage:
    python main.py                      # Interactive mode
    python main.py --city "Mumbai,IN"   # Direct city lookup
    python main.py --lat 28.6 --lon 77.2  # Coordinate lookup
"""

import argparse
import sys
import re

from weather import fetch_weather_by_city, fetch_weather_by_coords, WeatherError
from crops import load_crop_database, CropDatabaseError
from regions import classify_region, region_description
from recommender import recommend_crops, format_recommendations, _get_current_season
from config import TOP_N_CROPS


def parse_arguments():
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description="Crop Recommendation System based on real-time weather data."
    )
    parser.add_argument(
        "--city", type=str, default=None,
        help='City name (e.g., "London", "Mumbai,IN", "Tokyo,JP")'
    )
    parser.add_argument(
        "--lat", type=float, default=None,
        help="Latitude for coordinate-based lookup"
    )
    parser.add_argument(
        "--lon", type=float, default=None,
        help="Longitude for coordinate-based lookup"
    )
    parser.add_argument(
        "--top", type=int, default=TOP_N_CROPS,
        help=f"Number of crops to recommend (default: {TOP_N_CROPS})"
    )
    return parser.parse_args()


def _parse_coordinate_input(text: str):
    """
    Try to extract lat, lon from free-form text like '28.6, 77.2'.
    Returns (lat, lon) or None.
    """
    match = re.match(
        r"^\s*(-?\d+(?:\.\d+)?)\s*[,\s]\s*(-?\d+(?:\.\d+)?)\s*$", text
    )
    if match:
        return float(match.group(1)), float(match.group(2))
    return None


def interactive_mode(top_n: int):
    """Run the system in interactive (prompt-based) mode."""
    print()
    print("+" + "=" * 58 + "+")
    print("|" + " CROP RECOMMENDATION SYSTEM — Interactive Mode ".center(58) + "|")
    print("+" + "=" * 58 + "+")
    print()
    print("  Enter a location to get crop recommendations:")
    print("    - City name     : Mumbai, London,GB, Tokyo,JP")
    print("    - Coordinates   : 28.61, 77.23")
    print("    - Type 'quit' to exit")
    print()

    while True:
        try:
            user_input = input("  Location > ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n  Goodbye!")
            break

        if not user_input:
            continue
        if user_input.lower() in ("quit", "exit", "q"):
            print("  Goodbye!")
            break

        coords = _parse_coordinate_input(user_input)
        try:
            if coords:
                lat, lon = coords
                print(f"\n  Fetching weather for ({lat}, {lon})...")
                weather = fetch_weather_by_coords(lat, lon)
            else:
                print(f"\n  Fetching weather for '{user_input}'...")
                weather = fetch_weather_by_city(user_input)

            _process_and_display(weather, top_n)

        except WeatherError as e:
            print(f"\n  [Weather Error] {e}\n")
        except CropDatabaseError as e:
            print(f"\n  [Database Error] {e}\n")
        except Exception as e:
            print(f"\n  [Unexpected Error] {e}\n")

        print()


def _process_and_display(weather, top_n: int):
    """Core pipeline: classify region → load crops → recommend → display."""
    # Estimate annual rainfall
    est_rain = weather.estimated_annual_rainfall_mm()

    # Classify climatic region
    location_regions = classify_region(
        latitude=weather.latitude,
        temperature=weather.temperature,
        humidity=weather.humidity,
        rainfall_est_mm=est_rain,
    )
    region_desc = region_description(location_regions)

    # Current month & season
    month = weather.current_month()
    current_season = _get_current_season(month, weather.latitude)

    # Load crop database
    crop_df = load_crop_database()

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

    # Format and print
    report = format_recommendations(
        recommendations,
        weather_summary=weather.summary(),
        region_desc=region_desc,
        current_season=current_season,
    )
    print(report)


def main():
    args = parse_arguments()

    try:
        if args.city:
            print(f"\n  Fetching weather for '{args.city}'...")
            weather = fetch_weather_by_city(args.city)
            _process_and_display(weather, args.top)

        elif args.lat is not None and args.lon is not None:
            print(f"\n  Fetching weather for ({args.lat}, {args.lon})...")
            weather = fetch_weather_by_coords(args.lat, args.lon)
            _process_and_display(weather, args.top)

        elif args.lat is not None or args.lon is not None:
            print("  Error: Both --lat and --lon must be provided together.")
            sys.exit(1)

        else:
            interactive_mode(args.top)

    except WeatherError as e:
        print(f"\n  [Weather Error] {e}")
        sys.exit(1)
    except CropDatabaseError as e:
        print(f"\n  [Database Error] {e}")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\n  Interrupted. Goodbye!")
    except Exception as e:
        print(f"\n  [Unexpected Error] {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
