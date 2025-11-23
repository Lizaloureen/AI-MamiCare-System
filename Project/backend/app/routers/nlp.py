"""NLP analysis endpoints."""

from fastapi import APIRouter

from ..models.nlp import TextAnalysisRequest, TextAnalysisResponse
from ..services.nlp_service import analyze_text

router = APIRouter(prefix="/nlp")


@router.post("/analyze", response_model=TextAnalysisResponse)
async def analyze_endpoint(payload: TextAnalysisRequest) -> TextAnalysisResponse:
    return await analyze_text(payload.text, payload.language or "en")
