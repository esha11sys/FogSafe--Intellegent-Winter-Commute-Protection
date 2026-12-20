"""FogSafe backend input validation and security utilities."""

from typing import Any
import math


MAX_COORDINATE_ABS_LATITUDE = 90
MAX_COORDINATE_ABS_LONGITUDE = 180

MAX_TEXT_LENGTH = 200
MAX_SEGMENTS = 100


class SecurityValidationError(ValueError):
    """Raised when incoming user data fails validation."""


def validate_coordinate(
    latitude: Any,
    longitude: Any,
) -> tuple[float, float]:
    """Validate geographic coordinates."""

    if isinstance(latitude, bool) or isinstance(longitude, bool):
        raise SecurityValidationError(
            "Coordinates must be numeric."
        )

    try:
        lat = float(latitude)
        lon = float(longitude)
    except (TypeError, ValueError):
        raise SecurityValidationError(
            "Coordinates must be numeric."
        )

    if not math.isfinite(lat) or not math.isfinite(lon):
        raise SecurityValidationError(
            "Coordinates must be finite numbers."
        )

    if not -MAX_COORDINATE_ABS_LATITUDE <= lat <= MAX_COORDINATE_ABS_LATITUDE:
        raise SecurityValidationError(
            "Latitude must be between -90 and 90."
        )

    if not -MAX_COORDINATE_ABS_LONGITUDE <= lon <= MAX_COORDINATE_ABS_LONGITUDE:
        raise SecurityValidationError(
            "Longitude must be between -180 and 180."
        )

    return lat, lon


def validate_place_name(value: Any, field_name: str) -> str:
    """Validate origin or destination text."""

    if not isinstance(value, str):
        raise SecurityValidationError(
            f"{field_name} must be text."
        )

    cleaned = value.strip()

    if not cleaned:
        raise SecurityValidationError(
            f"{field_name} cannot be empty."
        )

    if len(cleaned) > MAX_TEXT_LENGTH:
        raise SecurityValidationError(
            f"{field_name} is too long."
        )

    if any(ord(character) < 32 for character in cleaned):
        raise SecurityValidationError(
            f"{field_name} contains invalid characters."
        )

    return cleaned


def validate_segment_count(value: Any) -> int:
    """Validate a requested route segment count."""

    if isinstance(value, bool) or not isinstance(value, int):
        raise SecurityValidationError(
            "Segment count must be an integer."
        )

    if not 1 <= value <= MAX_SEGMENTS:
        raise SecurityValidationError(
            f"Segment count must be between 1 and {MAX_SEGMENTS}."
        )

    return value


def validate_weather_payload(
    weather: Any,
) -> dict[str, Any]:
    """Validate the structure of a weather payload."""

    if not isinstance(weather, dict):
        raise SecurityValidationError(
            "Weather data must be an object."
        )

    allowed_fields = {
        "temperature_c",
        "visibility_m",
        "precipitation_mm_per_hour",
        "wind_speed_ms",
        "alert_level",
    }

    cleaned = {}

    for field in allowed_fields:
        value = weather.get(field)

        if value is None:
            cleaned[field] = None
            continue

        if isinstance(value, bool):
            raise SecurityValidationError(
                f"{field} must be numeric."
            )

        try:
            number = float(value)
        except (TypeError, ValueError):
            raise SecurityValidationError(
                f"{field} must be numeric."
            )

        if not math.isfinite(number):
            raise SecurityValidationError(
                f"{field} must be finite."
            )

        cleaned[field] = number

    non_negative_fields = {
        "visibility_m",
        "precipitation_mm_per_hour",
        "wind_speed_ms",
    }

    for field in non_negative_fields:
        value = cleaned[field]

        if value is not None and value < 0:
            raise SecurityValidationError(
                f"{field} cannot be negative."
            )

    alert_level = cleaned["alert_level"]

    if alert_level is not None and not 0 <= alert_level <= 100:
        raise SecurityValidationError(
            "Alert level must be between 0 and 100."
        )

    return cleaned