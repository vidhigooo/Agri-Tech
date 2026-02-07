"""
Recommendation engine – scores crops against current weather, season,
and region, then returns the top-N recommendations with explanations.
"""

import pandas as pd
from datetime import datetime
from typing import List, Dict, Any

from config import TOP_N_CROPS


# ──────────────────────────────────────────────────────────────────────
#  Season mapping: month → Indian agricultural seasons & hemisphere
# ──────────────────────────────────────────────────────────────────────
_MONTH_TO_SEASON = {
    # Northern hemisphere: kharif (Jun-Oct), rabi (Nov-Mar), zaid/summer (Apr-May)
    "north": {
        1: "rabi", 2: "rabi", 3: "rabi",
        4: "zaid", 5: "zaid",
        6: "kharif", 7: "kharif", 8: "kharif", 9: "kharif", 10: "kharif",
        11: "rabi", 12: "rabi",
    },
    # Southern hemisphere: reversed
    "south": {
        1: "kharif", 2: "kharif", 3: "kharif",
        4: "rabi", 5: "rabi",
        6: "rabi", 7: "rabi", 8: "rabi", 9: "rabi",
        10: "zaid", 11: "zaid", 12: "kharif",
    },
}


def _get_current_season(month: int, latitude: float) -> str:
    """Determine the agricultural season from month and hemisphere."""
    hemisphere = "north" if latitude >= 0 else "south"
    return _MONTH_TO_SEASON[hemisphere].get(month, "all-season")


# ──────────────────────────────────────────────────────────────────────
#  Scoring functions
# ──────────────────────────────────────────────────────────────────────

def _score_temperature(temp: float, row: pd.Series) -> float:
    """Score 0–1 for how well current temperature fits the crop's range."""
    lo, hi = row["min_temp_c"], row["max_temp_c"]
    if lo <= temp <= hi:
        mid = (lo + hi) / 2
        half = (hi - lo) / 2
        # Best score at the centre of the range, slight penalty at edges
        return 1.0 - 0.25 * (abs(temp - mid) / half) if half else 1.0
    # Outside the range — harsh linear penalty
    distance = min(abs(temp - lo), abs(temp - hi))
    return max(0.0, 1.0 - distance / 10.0)


def _score_humidity(humidity: float, row: pd.Series) -> float:
    """Score 0–1 for humidity fit."""
    lo, hi = row["min_humidity"], row["max_humidity"]
    if lo <= humidity <= hi:
        return 1.0
    distance = min(abs(humidity - lo), abs(humidity - hi))
    return max(0.0, 1.0 - distance / 30.0)


def _score_rainfall(est_annual_mm: float, row: pd.Series) -> float:
    """Score 0–1 for estimated annual rainfall fit."""
    lo, hi = row["min_rainfall_mm"], row["max_rainfall_mm"]
    if lo <= est_annual_mm <= hi:
        return 1.0
    distance = min(abs(est_annual_mm - lo), abs(est_annual_mm - hi))
    max_penalty = max(lo, 800)  # scale penalty relative to crop needs
    return max(0.0, 1.0 - distance / max_penalty)


def _score_region(location_regions: List[str], crop_regions: List[str]) -> float:
    """Score 0–1 for region overlap.  0 if no overlap at all."""
    loc_set = set(r.lower() for r in location_regions)
    crop_set = set(r.lower() for r in crop_regions)
    overlap = loc_set & crop_set
    if not overlap:
        return 0.0
    # More overlap → higher score
    return min(1.0, 0.75 + 0.125 * len(overlap))


def _score_season(crop_season: str, current_season: str) -> float:
    """
    Score 0–1 for whether now is the right planting season.
    'annual' and 'all-season' crops always score 1.0.
    """
    cs = str(crop_season).lower().strip()
    if cs in ("annual", "all-season", "nan", ""):
        return 1.0
    if current_season.lower() == cs:
        return 1.0
    # Adjacent season gets partial credit
    season_order = ["rabi", "zaid", "kharif"]
    if cs in season_order and current_season in season_order:
        diff = abs(season_order.index(cs) - season_order.index(current_season))
        if diff == 1:
            return 0.5
    return 0.15


# ──────────────────────────────────────────────────────────────────────
#  Main recommendation logic
# ──────────────────────────────────────────────────────────────────────

def recommend_crops(
    temperature: float,
    humidity: float,
    est_annual_rainfall_mm: float,
    location_regions: List[str],
    crop_df: pd.DataFrame,
    current_month: int,
    latitude: float,
    top_n: int = TOP_N_CROPS,
) -> List[Dict[str, Any]]:
    """
    Score every crop and return the top-N sorted by composite score.
    """
    current_season = _get_current_season(current_month, latitude)

    # Weights (sum to 1.0)
    W = {"temp": 0.30, "humidity": 0.15, "rain": 0.15, "region": 0.25, "season": 0.15}

    results = []
    for _, row in crop_df.iterrows():
        ts = _score_temperature(temperature, row)
        hs = _score_humidity(humidity, row)
        rs = _score_rainfall(est_annual_rainfall_mm, row)
        gs = _score_region(location_regions, row["region_list"])
        ss = _score_season(row.get("season", ""), current_season)

        composite = (
            W["temp"] * ts
            + W["humidity"] * hs
            + W["rain"] * rs
            + W["region"] * gs
            + W["season"] * ss
        ) * 100

        reasons = _build_reasons(
            ts, hs, rs, gs, ss,
            temperature, humidity, est_annual_rainfall_mm,
            location_regions, current_season, row,
        )

        results.append({
            "crop": row["crop_name"],
            "score": round(composite, 1),
            "temp_fit": round(ts * 100, 1),
            "humidity_fit": round(hs * 100, 1),
            "rainfall_fit": round(rs * 100, 1),
            "region_fit": round(gs * 100, 1),
            "season_fit": round(ss * 100, 1),
            "reasons": reasons,
            "details": row,
        })

    results.sort(key=lambda x: x["score"], reverse=True)
    for i, r in enumerate(results, 1):
        r["rank"] = i

    return results[:top_n]


# ──────────────────────────────────────────────────────────────────────
#  Reason builder
# ──────────────────────────────────────────────────────────────────────

def _build_reasons(
    ts, hs, rs, gs, ss,
    temp, hum, rain,
    loc_regions, current_season, row,
) -> List[str]:
    """Generate clear, honest explanations for the recommendation."""
    reasons = []

    # --- Temperature ---
    lo_t, hi_t = row["min_temp_c"], row["max_temp_c"]
    if ts >= 0.85:
        reasons.append(f"Temperature {temp:.1f} °C is ideal (needs {lo_t}–{hi_t} °C).")
    elif ts >= 0.55:
        reasons.append(f"Temperature {temp:.1f} °C is acceptable (ideal {lo_t}–{hi_t} °C).")
    else:
        reasons.append(f"Temperature {temp:.1f} °C is outside range (needs {lo_t}–{hi_t} °C).")

    # --- Humidity ---
    lo_h, hi_h = row["min_humidity"], row["max_humidity"]
    if hs >= 0.85:
        reasons.append(f"Humidity {hum}% matches well (needs {lo_h}–{hi_h}%).")
    elif hs >= 0.5:
        reasons.append(f"Humidity {hum}% is acceptable (ideal {lo_h}–{hi_h}%).")
    else:
        reasons.append(f"Humidity {hum}% is a poor fit (needs {lo_h}–{hi_h}%).")

    # --- Rainfall ---
    lo_r, hi_r = row["min_rainfall_mm"], row["max_rainfall_mm"]
    if rs >= 0.85:
        reasons.append(f"Est. annual rainfall ~{rain:.0f} mm fits well (needs {lo_r}–{hi_r} mm).")
    elif rs >= 0.5:
        reasons.append(f"Est. annual rainfall ~{rain:.0f} mm is within reach (ideal {lo_r}–{hi_r} mm).")
    else:
        reasons.append(f"Est. annual rainfall ~{rain:.0f} mm differs from needs ({lo_r}–{hi_r} mm).")

    # --- Region ---
    overlap = set(r.lower() for r in loc_regions) & set(row["region_list"])
    if overlap:
        reasons.append(f"Climate zone match: {', '.join(r.capitalize() for r in sorted(overlap))}.")
    else:
        reasons.append("Climate zone is not ideal for this crop.")

    # --- Season ---
    crop_season = str(row.get("season", "")).strip().lower()
    if crop_season in ("annual", "all-season"):
        reasons.append(f"Can be grown year-round.")
    elif ss >= 0.85:
        reasons.append(f"Now is {current_season.capitalize()} season — ideal planting time ({crop_season}).")
    elif ss >= 0.4:
        reasons.append(f"Current season ({current_season.capitalize()}) is close to ideal ({crop_season}).")
    else:
        reasons.append(f"Best planted in {crop_season.capitalize()} season (current: {current_season.capitalize()}).")

    # --- Soil ---
    soil = row.get("soil_type", "")
    if soil and pd.notna(soil):
        reasons.append(f"Prefers {soil} soil.")

    return reasons


# ──────────────────────────────────────────────────────────────────────
#  Output formatter
# ──────────────────────────────────────────────────────────────────────

def format_recommendations(
    recommendations: List[Dict[str, Any]],
    weather_summary: str,
    region_desc: str,
    current_season: str,
) -> str:
    """Format the full recommendation output as a printable string."""
    W = 72
    lines = []

    # Header
    lines.append("")
    lines.append("+" + "=" * (W - 2) + "+")
    lines.append("|" + "CROP RECOMMENDATION REPORT".center(W - 2) + "|")
    lines.append("+" + "=" * (W - 2) + "+")

    # Weather section
    lines.append("")
    lines.append("  CURRENT WEATHER CONDITIONS")
    lines.append("  " + "-" * 40)
    lines.append(weather_summary)

    # Region & season
    lines.append("")
    lines.append(f"  Climate Region : {region_desc}")
    lines.append(f"  Current Season : {current_season.capitalize()}")

    # Recommendations
    lines.append("")
    lines.append("+" + "-" * (W - 2) + "+")
    lines.append("|" + f" TOP {len(recommendations)} RECOMMENDED CROPS".ljust(W - 2) + "|")
    lines.append("+" + "-" * (W - 2) + "+")

    for rec in recommendations:
        lines.append("")

        # Rank & name with score bar
        score = rec["score"]
        bar_len = int(score / 100 * 20)
        bar = "█" * bar_len + "░" * (20 - bar_len)
        lines.append(f"  #{rec['rank']}  {rec['crop']}")
        lines.append(f"      Score: {bar} {score:.1f}/100")

        # Sub-scores as compact line
        lines.append(
            f"      Temp: {rec['temp_fit']:.0f}  "
            f"Humidity: {rec['humidity_fit']:.0f}  "
            f"Rain: {rec['rainfall_fit']:.0f}  "
            f"Region: {rec['region_fit']:.0f}  "
            f"Season: {rec['season_fit']:.0f}"
        )

        # Description
        desc = rec["details"].get("description", "")
        if desc and pd.notna(desc):
            lines.append(f"      {desc}")

        # Reasons
        for reason in rec["reasons"]:
            lines.append(f"        - {reason}")

    # Footer
    lines.append("")
    lines.append("+" + "-" * (W - 2) + "+")
    lines.append("  Note: Rainfall is estimated from climate zone and current")
    lines.append("  humidity. Consult local agricultural services for detailed")
    lines.append("  planting guidance specific to your soil and micro-climate.")
    lines.append("+" + "-" * (W - 2) + "+")
    lines.append("")

    return "\n".join(lines)
