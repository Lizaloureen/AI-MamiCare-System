"""MamiCare backend package."""

from fastapi import FastAPI


def create_app() -> FastAPI:
    """Factory primarily used for testing; returns FastAPI instance from main."""
    from .main import app

    return app


__all__ = ["create_app"]
