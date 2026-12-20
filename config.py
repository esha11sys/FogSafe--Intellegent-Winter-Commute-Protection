"""
FogSafe application configuration.
Loads private environment variables on the backend.
"""

import os
from pathlib import Path

from dotenv import load_dotenv


# Locate backend/.env regardless of the terminal's working directory.
BACKEND_DIR = Path(__file__).resolve().parent.parent
ENV_FILE = BACKEND_DIR / ".env"

load_dotenv(ENV_FILE)

APP_NAME = "FogSafe"
APP_VERSION = "1.0.0"

WEATHER_PROVIDER = os.getenv(
    "WEATHER_PROVIDER",
    "openmeteo"
).strip().lower()

OPENWEATHER_API_KEY = os.getenv(
    "OPENWEATHER_API_KEY"
)

ALLOWED_ORIGINS = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://127.0.0.1:5174",
    "http://localhost:5174",
    "http://127.0.0.1:5175",
    "http://localhost:5175"
]

REQUEST_TIMEOUT = 15.0

if WEATHER_PROVIDER not in {"openmeteo", "openweather"}:
    raise ValueError(
        "WEATHER_PROVIDER must be 'openmeteo' or 'openweather'."
    )
