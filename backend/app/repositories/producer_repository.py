"""
Repositorio de Acceso a Datos para la entidad ProducerModel.
Encapsula las consultas SQL mediante SQLAlchemy 2.x.
"""
from typing import List, Optional
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.models.producer import ProducerModel


class ProducerRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, producer_id: int) -> Optional[ProducerModel]:
        """Obtiene un productor por su ID primario."""
        stmt = select(ProducerModel).where(ProducerModel.id == producer_id)
        return self.db.execute(stmt).scalar_one_or_none()

    def get_by_document_number(self, document_number: str) -> Optional[ProducerModel]:
        """Obtiene un productor por su número de documento de identidad."""
        stmt = select(ProducerModel).where(ProducerModel.document_number == document_number)
        return self.db.execute(stmt).scalar_one_or_none()

    def get_all(self) -> List[ProducerModel]:
        """Obtiene el listado completo de productores registrados en orden descendente por ID."""
        stmt = select(ProducerModel).order_by(ProducerModel.id.desc())
        return list(self.db.execute(stmt).scalars().all())

    def create(self, producer: ProducerModel) -> ProducerModel:
        """Persiste un nuevo objeto ProducerModel en la base de datos."""
        self.db.add(producer)
        self.db.commit()
        self.db.refresh(producer)
        return producer