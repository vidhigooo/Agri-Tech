"""
Crop database module – loads and manages the crop information using pandas.
"""

import pandas as pd
from typing import List, Optional

from config import CROP_DATABASE_PATH


class CropDatabaseError(Exception):
    """Custom exception for crop database errors."""
    pass


def load_crop_database(path: Optional[str] = None) -> pd.DataFrame:
    """
    Load the crop database from CSV into a pandas DataFrame.

    Each row represents a crop with columns:
        crop_name, min_temp_c, max_temp_c, min_rainfall_mm, max_rainfall_mm,
        min_humidity, max_humidity, suitable_regions, soil_type, season,
        growth_duration_days, description
    """
    csv_path = path or CROP_DATABASE_PATH
    try:
        df = pd.read_csv(csv_path)
    except FileNotFoundError:
        raise CropDatabaseError(f"Crop database file not found at: {csv_path}")
    except pd.errors.ParserError as e:
        raise CropDatabaseError(f"Error parsing crop database CSV: {e}")

    required_cols = {
        "crop_name", "min_temp_c", "max_temp_c",
        "min_rainfall_mm", "max_rainfall_mm",
        "min_humidity", "max_humidity",
        "suitable_regions",
    }
    missing = required_cols - set(df.columns)
    if missing:
        raise CropDatabaseError(f"Crop database is missing columns: {missing}")

    # Pre-process: split region strings into lists
    df["region_list"] = df["suitable_regions"].apply(
        lambda x: [r.strip().lower() for r in str(x).split(";")]
    )
    return df


def get_crop_names(df: pd.DataFrame) -> List[str]:
    """Return all crop names in the database."""
    return df["crop_name"].tolist()


def add_crop(
    df: pd.DataFrame,
    crop_name: str,
    min_temp: float,
    max_temp: float,
    min_rain: float,
    max_rain: float,
    min_hum: float,
    max_hum: float,
    regions: str,
    soil_type: str = "",
    season: str = "",
    growth_days: int = 0,
    description: str = "",
) -> pd.DataFrame:
    """
    Add a new crop entry to the DataFrame (in-memory).
    To persist, call save_crop_database afterwards.
    """
    new_row = {
        "crop_name": crop_name,
        "min_temp_c": min_temp,
        "max_temp_c": max_temp,
        "min_rainfall_mm": min_rain,
        "max_rainfall_mm": max_rain,
        "min_humidity": min_hum,
        "max_humidity": max_hum,
        "suitable_regions": regions,
        "soil_type": soil_type,
        "season": season,
        "growth_duration_days": growth_days,
        "description": description,
        "region_list": [r.strip().lower() for r in regions.split(";")],
    }
    return pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)


def save_crop_database(df: pd.DataFrame, path: Optional[str] = None):
    """Save the DataFrame back to CSV (drops the helper column)."""
    csv_path = path or CROP_DATABASE_PATH
    cols_to_save = [c for c in df.columns if c != "region_list"]
    df[cols_to_save].to_csv(csv_path, index=False)
