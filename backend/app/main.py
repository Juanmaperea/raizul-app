"""
Punto de Entrada de la Aplicación FastAPI Backend.
Carga la configuración, registra routers y expone endpoints.
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.api.v1 import api_v1_router

app = FastAPI(
    title=settings.PROJECT_NAME,
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configuración de CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Incluir el Router v1 de la API
app.include_router(api_v1_router, prefix=settings.API_V1_STR)


@app.get("/health", tags=["Salud Root"])
def root_health():
    """Endpoint de salud alternativo en la raíz para orquestadores Docker."""
    return {
        "status": "healthy",
        "project": settings.PROJECT_NAME
    }


@app.get("/", tags=["Root"])
def root():
    return {
        "message": "Bienvenido al Backend del Sistema RAIZUL",
        "docs": "/docs",
        "health": f"{settings.API_V1_STR}/health"
    }