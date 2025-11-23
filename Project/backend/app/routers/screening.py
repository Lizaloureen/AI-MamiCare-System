"""Screening endpoints."""

from fastapi import APIRouter, HTTPException, Query

from ..db.mongo import get_database
from ..models.screening import (
    EPDSResultModel,
    EPDSStartResponse,
    EPDSSubmitRequest,
)
from ..services.epds_service import evaluate_epds, get_epds_questions

router = APIRouter(prefix="/screening")


@router.get("/epds/start", response_model=EPDSStartResponse)
async def start_epds(language: str = Query("en", description="Language code (en, sw, ki)")) -> EPDSStartResponse:
    return get_epds_questions(language)


@router.post("/epds/submit", response_model=EPDSResultModel)
async def submit_epds(payload: EPDSSubmitRequest) -> EPDSResultModel:
    return await evaluate_epds(payload)


@router.get("/epds/latest", response_model=EPDSResultModel)
async def get_latest_epds(user_id: str = Query(..., description="User ID")) -> EPDSResultModel:
    """Get the most recent EPDS result for a user."""
    db = get_database()
    
    # Find the most recent EPDS submission for this user
    result = await db.epds_results.find_one(
        {"user_id": user_id},
        sort=[("submitted_at", -1)]
    )
    
    if not result:
        raise HTTPException(status_code=404, detail="No EPDS results found for this user")
    
    # Convert MongoDB document to EPDSResultModel
    return EPDSResultModel(**result)


@router.get("/epds/latest/{session_id}", response_model=EPDSResultModel)
async def get_latest_epds_by_session(session_id: str) -> EPDSResultModel:
    """Get the most recent EPDS result for a session."""
    db = get_database()
    
    # Find the most recent EPDS submission for this session
    result = await db.epds_results.find_one(
        {"session_id": session_id},
        sort=[("submitted_at", -1)]
    )
    
    if not result:
        raise HTTPException(status_code=404, detail="Not Found")
    
    # Convert MongoDB document to EPDSResultModel
    return EPDSResultModel(**result)
