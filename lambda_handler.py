"""AWS Lambda entry point for FogSafe."""

from mangum import Mangum
from app.main import app

handler = Mangum(app, lifespan="off")