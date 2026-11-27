# Punto de Entrada de la Aplicación Backend FastAPI. Configura middlewares, endpoints base y verificación de salud:
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings

app = FastAPI(
    title = settings.PROJECT_NAME,
    openapi_url = f"{settings.API_V1_STR}/openapi.json",
    docs_url = "/docs",
    redoc_url = "/redoc"
)

# Configuración de CORS para permitir la comunicación con el Frontend React:
app.add_middleware(
    CORSMiddleware,
    allow_origins = ["*"],
    allow_credentials = True,
    allow_methods = ["*"],
    allow_headers = ["*"],
)


# Endpoint de verificación de salud utilizado por Docker Healthcheck:
@app.get("/health", tags=["Health"])
def health_check():
    return {
        "status": "healthy",
        "project": settings.PROJECT_NAME,
        "version": "1.0.0"
    }


@app.get("/", tags=["Root"])
def root():
    return {
        "message": "Bienvenido a la API del Sistema RAIZUL",
        "docs": "/docs"
    }
