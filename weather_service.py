"""FogSafe server-side weather integration."""

from typing import Any
from math import isfinite

import httpx

from app import config


OPEN_METEO_URL = "https://api.open-meteo.com/v1/forecast"
OPEN_WEATHER_URL = "https://api.openweathermap.org/data/3.0/onecall"


class WeatherServiceError(Exception):
    """Weather provider or response error."""


def validate_coordinates(latitude: float, longitude: float) -> None:
    if not -90 <= latitude <= 90:
        raise ValueError("Invalid latitude.")

    if not -180 <= longitude <= 180:
        raise ValueError("Invalid longitude.")


def to_float(value: Any) -> float | None:
    if value is None or isinstance(value, bool):
        return None

    try:
        result = float(value)
    except (TypeError, ValueError):
        return None

    return result if isfinite(result) else None


async def fetch_json(
    client: httpx.AsyncClient,
    url: str,
    params: dict[str, Any],
) -> dict[str, Any]:

    try:
        response = await client.get(url, params=params)
        response.raise_for_status()
        data = response.json()

    except httpx.TimeoutException as exc:
        raise WeatherServiceError(
            "Weather request timed out."
        ) from exc

    except httpx.HTTPStatusError as exc:
        raise WeatherServiceError(
            f"Weather provider returned HTTP {exc.response.status_code}."
        ) from exc

    except httpx.HTTPError as exc:
        raise WeatherServiceError(
            "Weather connection failed."
        ) from exc

    except ValueError as exc:
        raise WeatherServiceError(
            "Invalid weather response."
        ) from exc

    if not isinstance(data, dict):
        raise WeatherServiceError(
            "Unexpected weather response format."
        )

    return data


def normalize_openmeteo(data: dict[str, Any]) -> dict[str, Any]:
    current = data.get("current")

    if not isinstance(current, dict):
        raise WeatherServiceError(
            "Current weather data is missing."
        )

    wind_kmh = to_float(current.get("wind_speed_10m"))

    return {
        "temperature_c": to_float(
            current.get("temperature_2m")
        ),
        "visibility_m": to_float(
            current.get("visibility")
        ),
        "precipitation_mm_per_hour": to_float(
            current.get("precipitation")
        ),
        "wind_speed_ms": (
            wind_kmh / 3.6
            if wind_kmh is not None
            else None
        ),
        "alert_level": None,
        "provider": "openmeteo",
        "observed_at": current.get("time"),
    }


def normalize_openweather(data: dict[str, Any]) -> dict[str, Any]:
    current = data.get("current")

    if not isinstance(current, dict):
        raise WeatherServiceError(
            "Current weather data is missing."
        )

    rain = current.get("rain")

    if not isinstance(rain, dict):
        rain = {}

    return {
        "temperature_c": to_float(
            current.get("temp")
        ),
        "visibility_m": to_float(
            current.get("visibility")
        ),
        "precipitation_mm_per_hour": to_float(
            rain.get("1h")
        ),
        "wind_speed_ms": to_float(
            current.get("wind_speed")
        ),
        "alert_level": None,
        "provider": "openweather",
        "observed_at": current.get("dt"),
    }


async def get_weather(
    latitude: float,
    longitude: float,
) -> dict[str, Any]:

    validate_coordinates(latitude, longitude)

    async with httpx.AsyncClient(
        timeout=config.REQUEST_TIMEOUT
    ) as client:

        if config.WEATHER_PROVIDER == "openmeteo":

            params = {
                "latitude": latitude,
                "longitude": longitude,
                "current": (
                    "temperature_2m,precipitation,"
                    "visibility,wind_speed_10m"
                ),
                "wind_speed_unit": "kmh",
                "timezone": "UTC",
            }

            data = await fetch_json(
                client,
                OPEN_METEO_URL,
                params,
            )

            result = normalize_openmeteo(data)

        elif config.WEATHER_PROVIDER == "openweather":

            if not config.OPENWEATHER_API_KEY:
                raise WeatherServiceError(
                    "OpenWeather API key is not configured."
                )

            params = {
                "lat": latitude,
                "lon": longitude,
                "appid": config.OPENWEATHER_API_KEY,
                "units": "metric",
            }

            data = await fetch_json(
                client,
                OPEN_WEATHER_URL,
                params,
            )

            result = normalize_openweather(data)

        else:
            raise WeatherServiceError(
                "Unsupported weather provider."
            )

    result["latitude"] = latitude
    result["longitude"] = longitude

    return result