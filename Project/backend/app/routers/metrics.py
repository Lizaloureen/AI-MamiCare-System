"""Metrics endpoints."""

from fastapi import APIRouter

from ..models.metrics import ModelMetricsResponse
from ..services.metrics_service import get_model_metrics

router = APIRouter(prefix="/metrics")


@router.get("", response_model=ModelMetricsResponse)
async def fetch_metrics() -> ModelMetricsResponse:
    """Fetch model metrics - always returns heuristic metrics at minimum."""
    # This should never fail as it has fallbacks to heuristics
    return get_model_metrics()
