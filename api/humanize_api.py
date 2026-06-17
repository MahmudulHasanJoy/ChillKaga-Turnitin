"""Legacy entry point — use `uvicorn api.main:app` instead."""

from api.main import app

__all__ = ["app"]
