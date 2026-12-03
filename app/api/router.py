from fastapi import APIRouter

from app.api.routes import chat, education, finance


api_router = APIRouter()
api_router.include_router(education.router, prefix="/education", tags=["Education"])
api_router.include_router(finance.router, prefix="/finance", tags=["Finance"])
api_router.include_router(chat.router, tags=["Chat"])