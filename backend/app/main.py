"""
Punto de Entrada de la Aplicación FastAPI Backend.
Carga la configuración, registra routers y manejadores globales de excepciones.
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.api.v1 import api_v1_router
from app.core.exceptions import (
    ProducerAlreadyExistsException,
    ProducerNotFoundException,
    FarmAlreadyExistsException,
    FarmNotFoundException,
    InvalidGeoJSONException,
    producer_already_exists_handler,
    producer_not_found_handler,
    farm_already_exists_handler,
    farm_not_found_handler,
    invalid_geojson_handler
)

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

# Registrar Manejadores de Excepciones del Dominio
app.add_exception_handler(ProducerAlreadyExistsException, producer_already_exists_handler)
app.add_exception_handler(ProducerNotFoundException, producer_not_found_handler)
app.add_exception_handler(FarmAlreadyExistsException, farm_already_exists_handler)
app.add_exception_handler(FarmNotFoundException, farm_not_found_handler)
app.add_exception_handler(InvalidGeoJSONException, invalid_geojson_handler)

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