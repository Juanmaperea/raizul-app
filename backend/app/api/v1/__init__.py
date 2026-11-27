"""
Router Principal de la Versión 1 de la API (API v1).
"""
from fastapi import APIRouter
from app.api.v1.health import router as health_router
from app.api.v1.producers import router as producers_router
from app.api.v1.farms import router as farms_router

api_v1_router = APIRouter()
api_v1_router.include_router(health_router)
api_v1_router.include_router(producers_router)
api_v1_router.include_router(farms_router)