"""Session endpoints."""

from fastapi import APIRouter, HTTPException

from ..models.session import (
    SessionInitRequest,
    SessionModel,
    SessionUpdateRequest,
)
from ..services.session_service import (
    get_or_create_session,
    update_session_metadata,
)

router = APIRouter(prefix="/session")


@router.post("/init", response_model=SessionModel)
async def init_session(payload: SessionInitRequest) -> SessionModel:
    return await get_or_create_session(payload)


@router.patch("/{user_id}", response_model=SessionModel)
async def patch_session(user_id: str, payload: SessionUpdateRequest) -> SessionModel:
    session = await update_session_metadata(user_id, payload)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return session
