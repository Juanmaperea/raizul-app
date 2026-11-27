"""
Repositorio de Acceso a Datos para la entidad FarmModel.
Encapsula las consultas SQL relacionadas con fincas cacaoteras mediante SQLAlchemy 2.x.
"""
from typing import Optional
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.models.farm import FarmModel


class FarmRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_producer_id(self, producer_id: int) -> Optional[FarmModel]:
        """Obtiene la finca asociada a un productor específico por su producer_id."""
        stmt = select(FarmModel).where(FarmModel.producer_id == producer_id)
        return self.db.execute(stmt).scalar_one_or_none()

    def create(self, farm: FarmModel) -> FarmModel:
        """Persiste una nueva finca en la base de datos."""
        self.db.add(farm)
        self.db.commit()
        self.db.refresh(farm)
        return farm