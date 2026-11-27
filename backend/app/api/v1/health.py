"""
Endpoint de Comprobación de Salud (Health Check) de la API y la Base de Datos.
"""
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from sqlalchemy import text
from app.api.deps import get_db
from app.core.config import settings

router = APIRouter()


@router.get(
    "/health",
    status_code=status.HTTP_200_OK,
    summary="Comprobar la salud del sistema y la base de datos PostgreSQL",
    tags=["Salud"]
)
def check_health(db: Session = Depends(get_db)):
    """
    Verifica que la API FastAPI esté operativa y ejecuta una consulta simple SQL
    para comprobar la disponibilidad de PostgreSQL.
    """
    try:
        result = db.execute(text("SELECT 1")).scalar()
        db_status = "connected" if result == 1 else "unhealthy"
    except Exception as e:
        db_status = f"error: {str(e)}"

    return {
        "status": "healthy" if db_status == "connected" else "degraded",
        "project": settings.PROJECT_NAME,
        "version": "1.0.0",
        "database": db_status
    }