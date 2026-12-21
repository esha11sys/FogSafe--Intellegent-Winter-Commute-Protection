"""FogSafe route retrieval and segmentation service."""

from typing import Any
from math import radians, sin, cos, asin, sqrt

import httpx


OSRM_URL = "https://router.project-osrm.org/route/v1/driving"


class RouteServiceError(Exception):
    """Raised when route retrieval or processing fails."""


def validate_coordinates(
    latitude: float,
    longitude: float,
) -> None:
    if not -90 <= latitude <= 90:
        raise ValueError("Invalid latitude.")

    if not -180 <= longitude <= 180:
        raise ValueError("Invalid longitude.")


def haversine_distance(
    point_a: tuple[float, float],
    point_b: tuple[float, float],
) -> float:
    """Calculate distance between coordinates in kilometres."""

    lat1, lon1 = point_a
    lat2, lon2 = point_b

    earth_radius_km = 6371.0

    lat1 = radians(lat1)
    lon1 = radians(lon1)
    lat2 = radians(lat2)
    lon2 = radians(lon2)

    dlat = lat2 - lat1
    dlon = lon2 - lon1

    a = (
        sin(dlat / 2) ** 2
        + cos(lat1) * cos(lat2) * sin(dlon / 2) ** 2
    )

    return 2 * earth_radius_km * asin(sqrt(a))


def calculate_midpoint(
    point_a: tuple[float, float],
    point_b: tuple[float, float],
) -> tuple[float, float]:
    """Calculate an approximate midpoint between two coordinates."""

    return (
        (point_a[0] + point_b[0]) / 2,
        (point_a[1] + point_b[1]) / 2,
    )


def segment_route(
    coordinates: list[list[float]],
    segment_length_km: float = 5.0,
) -> list[dict[str, Any]]:
    """
    Divide route geometry into approximately equal-distance segments.

    OSRM coordinates are [longitude, latitude].
    Returned coordinates use latitude, longitude.
    """

    if segment_length_km <= 0:
        raise ValueError("Segment length must be positive.")

    if len(coordinates) < 2:
        raise ValueError("Route needs at least two coordinates.")

    points = []

    for coordinate in coordinates:
        if len(coordinate) < 2:
            raise ValueError("Invalid route coordinate.")

        longitude = float(coordinate[0])
        latitude = float(coordinate[1])

        validate_coordinates(latitude, longitude)

        points.append((latitude, longitude))

    segments = []
    segment_points = [points[0]]
    accumulated_distance = 0.0
    segment_number = 1

    for index in range(1, len(points)):
        previous = points[index - 1]
        current = points[index]

        distance = haversine_distance(previous, current)

        if distance == 0:
            continue

        accumulated_distance += distance
        segment_points.append(current)

        if accumulated_distance >= segment_length_km:
            midpoint = calculate_midpoint(
                segment_points[0],
                segment_points[-1],
            )

            segments.append({
                "segment_id": segment_number,
                "start": {
                    "latitude": segment_points[0][0],
                    "longitude": segment_points[0][1],
                },
                "end": {
                    "latitude": segment_points[-1][0],
                    "longitude": segment_points[-1][1],
                },
                "midpoint": {
                    "latitude": midpoint[0],
                    "longitude": midpoint[1],
                },
                "distance_km": round(
                    accumulated_distance, 2
                ),
            })

            segment_number += 1
            segment_points = [current]
            accumulated_distance = 0.0

    # Preserve the final portion of the route.
    if len(segment_points) >= 2 and accumulated_distance > 0:
        midpoint = calculate_midpoint(
            segment_points[0],
            segment_points[-1],
        )

        segments.append({
            "segment_id": segment_number,
            "start": {
                "latitude": segment_points[0][0],
                "longitude": segment_points[0][1],
            },
            "end": {
                "latitude": segment_points[-1][0],
                "longitude": segment_points[-1][1],
            },
            "midpoint": {
                "latitude": midpoint[0],
                "longitude": midpoint[1],
            },
            "distance_km": round(
                accumulated_distance, 2
            ),
        })

    return segments


async def get_route(
    origin_latitude: float,
    origin_longitude: float,
    destination_latitude: float,
    destination_longitude: float,
) -> dict[str, Any]:
    """Retrieve a driving route from the public OSRM demo server."""

    validate_coordinates(
        origin_latitude,
        origin_longitude,
    )

    validate_coordinates(
        destination_latitude,
        destination_longitude,
    )

    coordinates = (
        f"{origin_longitude},{origin_latitude};"
        f"{destination_longitude},{destination_latitude}"
    )

    params = {
        "overview": "full",
        "geometries": "geojson",
        "steps": "false",
    }

    try:
        async with httpx.AsyncClient(timeout=20.0) as client:
            response = await client.get(
                f"{OSRM_URL}/{coordinates}",
                params=params,
            )

            response.raise_for_status()
            data = response.json()

    except httpx.TimeoutException as exc:
        raise RouteServiceError(
            "Route request timed out."
        ) from exc

    except httpx.HTTPStatusError as exc:
        raise RouteServiceError(
            f"Routing service returned HTTP "
            f"{exc.response.status_code}."
        ) from exc

    except httpx.HTTPError as exc:
        raise RouteServiceError(
            "Could not connect to the routing service."
        ) from exc

    except ValueError as exc:
        raise RouteServiceError(
            "Invalid routing service response."
        ) from exc

    if data.get("code") != "Ok":
        raise RouteServiceError(
            "No driving route could be found."
        )

    routes = data.get("routes")

    if not isinstance(routes, list) or not routes:
        raise RouteServiceError(
            "No route information was returned."
        )

    route = routes[0]
    geometry = route.get("geometry", {})
    route_coordinates = geometry.get("coordinates")

    if not isinstance(route_coordinates, list):
        raise RouteServiceError(
            "Route geometry is missing."
        )

    segments = segment_route(route_coordinates)

    if not segments:
        raise RouteServiceError(
            "Could not divide the route into segments."
        )

    return {
        "distance_km": round(
            route.get("distance", 0) / 1000, 2
        ),
        "duration_minutes": round(
            route.get("duration", 0) / 60, 2
        ),
        "geometry": route_coordinates,
        "segments": segments,
        "segment_count": len(segments),
        "provider": "OSRM",
    }