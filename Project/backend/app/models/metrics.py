"""Pydantic models for model metrics reporting."""

from __future__ import annotations

from typing import Dict, List

from pydantic import BaseModel, Field


class MetricDetails(BaseModel):
    precision: float = Field(..., ge=0.0, le=1.0)
    recall: float = Field(..., ge=0.0, le=1.0)
    f1: float = Field(..., ge=0.0, le=1.0)


class ModelMetric(BaseModel):
    name: str
    description: str
    language_support: List[str]
    metrics: MetricDetails
    notes: str


class ModelMetricsResponse(BaseModel):
    models: List[ModelMetric]
    last_updated: str
