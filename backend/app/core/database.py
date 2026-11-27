"""
Configuración del Motor y Sesiones de Base de Datos con SQLAlchemy 2.x.
Define la Base Declarativa y el generador get_db para inyección de dependencias.
"""
from typing import Generator
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker, Session
from app.core.config import settings

# Creación del motor SQLAlchemy 2.x
engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,  # Verifica la conexión activa antes de ejecutar consultas
    echo=False           # Mantiene limpio el log (cambiar a True para depuración SQL)
)

# Fábrica de sesiones aisladas
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

# Clase Base para entidades ORM
Base = declarative_base()


def get_db() -> Generator[Session, None, None]:
    """
    Generador de sesión de base de datos para FastAPI (Depends).
    Garantiza una sesión por petición HTTP y su cierre automático en finally.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()