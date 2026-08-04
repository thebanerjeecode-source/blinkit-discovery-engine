"""Vercel / local FastAPI entrypoint. Must export `app`."""
from src.api.server import app

__all__ = ["app"]
