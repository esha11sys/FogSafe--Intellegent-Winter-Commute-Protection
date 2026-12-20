"""
FogSafe - Dynamic Weather Risk Intelligence Engine

Calculates weather-related risk for an individual route segment.

Important:
- Scores are prototype estimates, not certified road-safety predictions.
- Missing data is excluded from the weighted calculation.
- Temperature does not confirm road icing.
"""

from math import isfinite
from typing import Any


RISK_WEIGHTS = {
    "visibility": 0.40,
    "precipitation": 0.20,
    "wind": 0.15,
    "temperature": 0.15,
    "alerts": 0.10,
}


def clamp(value: float, minimum: float = 0.0,
          maximum: float = 100.0) -> float:
    return max(minimum, min(value, maximum))


def validate_number(value: Any, field: str) -> float:
    """Validate a numeric weather measurement."""

    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{field} must be a valid number.")

    result = float(value)

    if not isfinite(result):
        raise ValueError(f"{field} must be finite.")

    return result


def visibility_risk(visibility_m: float) -> float:
    if visibility_m < 0:
        raise ValueError("Visibility cannot be negative.")

    if visibility_m >= 10000:
        return 0
    if visibility_m >= 5000:
        return 15
    if visibility_m >= 2000:
        return 40
    if visibility_m >= 1000:
        return 65
    if visibility_m >= 500:
        return 85

    return 100


def precipitation_risk(precipitation_mm_per_hour: float) -> float:
    if precipitation_mm_per_hour < 0:
        raise ValueError("Precipitation cannot be negative.")

    if precipitation_mm_per_hour < 0.1:
        return 0
    if precipitation_mm_per_hour < 1:
        return 20
    if precipitation_mm_per_hour < 2.5:
        return 40
    if precipitation_mm_per_hour < 7.5:
        return 65
    if precipitation_mm_per_hour < 15:
        return 85

    return 100


def wind_risk(wind_speed_ms: float) -> float:
    if wind_speed_ms < 0:
        raise ValueError("Wind speed cannot be negative.")

    if wind_speed_ms < 5:
        return 0
    if wind_speed_ms < 10:
        return 20
    if wind_speed_ms < 15:
        return 45
    if wind_speed_ms < 20:
        return 70

    return 100


def temperature_risk(temperature_c: float) -> float:
    """
    Weak temperature-based icing indicator only.
    Does not establish actual road surface conditions.
    """

    if temperature_c <= 0:
        return 50
    if temperature_c <= 2:
        return 25

    return 0


def alert_risk(alert_level: float) -> float:
    if not 0 <= alert_level <= 100:
        raise ValueError("Alert level must be between 0 and 100.")

    return alert_level


def calculate_risk(weather: dict[str, Any]) -> dict[str, Any]:
    """
    Calculate a weighted weather risk score from 0 to 100.

    Accepted input fields:
        visibility_m
        precipitation_mm_per_hour
        wind_speed_ms
        temperature_c
        alert_level
    """

    if not isinstance(weather, dict):
        raise ValueError("Weather input must be a dictionary.")

    scorers = {
        "visibility": (
            "visibility_m",
            visibility_risk,
        ),
        "precipitation": (
            "precipitation_mm_per_hour",
            precipitation_risk,
        ),
        "wind": (
            "wind_speed_ms",
            wind_risk,
        ),
        "temperature": (
            "temperature_c",
            temperature_risk,
        ),
        "alerts": (
            "alert_level",
            alert_risk,
        ),
    }

    components = {}
    weighted_total = 0.0
    available_weight = 0.0

    for name, (field, scorer) in scorers.items():
        value = weather.get(field)

        if value is None:
            components[name] = {
                "available": False,
                "risk": None,
                "weight": RISK_WEIGHTS[name],
            }
            continue

        numeric_value = validate_number(value, field)
        component_score = scorer(numeric_value)
        weight = RISK_WEIGHTS[name]

        weighted_total += component_score * weight
        available_weight += weight

        components[name] = {
            "available": True,
            "risk": round(component_score, 2),
            "weight": weight,
        }

    if available_weight == 0:
        return {
            "score": None,
            "category": "UNKNOWN",
            "confidence": "NONE",
            "data_coverage": 0.0,
            "components": components,
            "message": "Insufficient weather data for risk assessment.",
        }

    score = round(weighted_total / available_weight, 2)
    data_coverage = round(available_weight * 100, 2)

    if score < 25:
        category = "LOW"
    elif score < 50:
        category = "MODERATE"
    elif score < 75:
        category = "HIGH"
    else:
        category = "VERY HIGH"

    if data_coverage >= 90:
        confidence = "HIGH"
    elif data_coverage >= 60:
        confidence = "MEDIUM"
    else:
        confidence = "LOW"

    return {
        "score": score,
        "category": category,
        "confidence": confidence,
        "data_coverage": data_coverage,
        "components": components,
        "message": (
            f"Weather-based route risk is {category.lower()}."
        ),
    }