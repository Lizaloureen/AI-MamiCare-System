"""Route modules for MamiCare API."""

from fastapi import APIRouter

from . import auth, session, nlp, screening, chat, metrics, whatsapp, safety, chat_context

api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(session.router, tags=["sessions"])
api_router.include_router(nlp.router, tags=["nlp"])
api_router.include_router(screening.router, tags=["screening"])
api_router.include_router(metrics.router, tags=["metrics"])
api_router.include_router(chat.router, tags=["chat"])
api_router.include_router(chat_context.router, tags=["chat-context"])
api_router.include_router(safety.router, tags=["safety"])
# Note: WhatsApp webhook is mounted directly in main.py to avoid /api prefix

__all__ = ["api_router"]
