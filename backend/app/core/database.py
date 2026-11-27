
# Gestión de Conexión a PostgreSQL utilizando SQLAlchemy 2.x. Esta archivo ofrece el generador get_db para la inyección de sesiones en endpoints:
from typing import Generator
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker, Session
from app.core.config import settings

# Motor de SQLAlchemy 2.x configurado con pool_pre_ping para verificar la salud de la conexión:
engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping = True,
    echo = False
)

# Fábrica de sesiones:
SessionLocal = sessionmaker(
    autocommit = False,
    autoflush = False,
    bind = engine
)

# Base Declarativa ORM:
Base = declarative_base()


#Inyector de dependencia para FastAPI. Proporciona una sesión de base de datos aislada por solicitud y la cierra al finalizar:
def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()