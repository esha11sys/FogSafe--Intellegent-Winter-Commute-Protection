"""FogSafe - FastAPI application entry point."""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from app import config
from app.risk_engine import calculate_risk
from app.route_service import get_route, RouteServiceError
from app.weather_service import get_weather, WeatherServiceError
from mangum import Mangum
from app.security import (
    validate_coordinate,
    SecurityValidationError,
)


app = FastAPI(
    title=config.APP_NAME,
    version=config.APP_VERSION,
    description=(
        "FogSafe evaluates weather-related risk "
        "along a driving route."
    ),
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=config.ALLOWED_ORIGINS,
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


class RouteRequest(BaseModel):
    origin_latitude: float = Field(ge=-90, le=90)
    origin_longitude: float = Field(ge=-180, le=180)

    destination_latitude: float = Field(ge=-90, le=90)
    destination_longitude: float = Field(ge=-180, le=180)


@app.get("/")
async def root():
    return {
        "application": config.APP_NAME,
        "version": config.APP_VERSION,
        "status": "running",
        "message": "Welcome to FogSafe API.",
    }


@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "application": config.APP_NAME,
    }


@app.post("/api/route-risk")
async def route_risk(request: RouteRequest):
    """
    Retrieve a driving route, sample weather at each
    segment midpoint, and calculate weather risk.
    """

    try:
        origin = validate_coordinate(
            request.origin_latitude,
            request.origin_longitude,
        )

        destination = validate_coordinate(
            request.destination_latitude,
            request.destination_longitude,
        )

        route = await get_route(
            origin[0],
            origin[1],
            destination[0],
            destination[1],
        )

        segment_results = []

        for segment in route["segments"]:
            midpoint = segment["midpoint"]

            weather = await get_weather(
                midpoint["latitude"],
                midpoint["longitude"],
            )

            risk = calculate_risk(weather)

            segment_results.append({
                "segment_id": segment["segment_id"],
                "start": segment["start"],
                "end": segment["end"],
                "midpoint": midpoint,
                "distance_km": segment["distance_km"],
                "weather": weather,
                "risk": risk,
            })

        available_scores = [
            item["risk"]["score"]
            for item in segment_results
            if item["risk"]["score"] is not None
        ]

        route_average_risk = (
            round(
                sum(available_scores) / len(available_scores),
                2,
            )
            if available_scores
            else None
        )

        maximum_segment_risk = (
            max(available_scores)
            if available_scores
            else None
        )

        return {
            "route": {
                "distance_km": route["distance_km"],
                "duration_minutes": route["duration_minutes"],
                "geometry": route["geometry"],
                "segment_count": route["segment_count"],
                "provider": route["provider"],
            },
            "route_risk": {
                "average_score": route_average_risk,
                "maximum_segment_score": maximum_segment_risk,
                "assessed_segments": len(available_scores),
                "total_segments": len(segment_results),
            },
            "segments": segment_results,
            "disclaimer": (
                "FogSafe provides prototype weather-based "
                "risk estimates, not certified road-safety "
                "predictions. Check official local advisories "
                "and actual road conditions."
            ),
        }

    except SecurityValidationError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc

    except RouteServiceError as exc:
        raise HTTPException(
            status_code=502,
            detail=str(exc),
        ) from exc

    except WeatherServiceError as exc:
        raise HTTPException(
            status_code=502,
            detail=str(exc),
        ) from exc

    except Exception as exc:
        # Do not expose internal exception details to API users.
        raise HTTPException(
            status_code=500,
            detail="An unexpected server error occurred.",
        ) from exc

