"""
Capa de Lógica de Negocio (Service Layer) para Productores.
Orquesta las validaciones de dominio y delega la persistencia al Repositorio.
"""
from typing import List
from sqlalchemy.orm import Session
from app.repositories.producer_repository import ProducerRepository
from app.models.producer import ProducerModel
from app.schemas.producer import ProducerCreateDTO
from app.core.exceptions import ProducerAlreadyExistsException, ProducerNotFoundException


class ProducerService:
    def __init__(self, db: Session):
        self.repository = ProducerRepository(db)

    def create_producer(self, dto: ProducerCreateDTO) -> ProducerModel:
        """
        Crea un nuevo productor verificando primero la unicidad del número de documento.
        Lanza ProducerAlreadyExistsException si el documento ya está en uso.
        """
        clean_doc = dto.document_number.strip()
        existing = self.repository.get_by_document_number(clean_doc)
        if existing:
            raise ProducerAlreadyExistsException(clean_doc)

        new_producer = ProducerModel(
            document_number=clean_doc,
            full_name=dto.full_name.strip(),
            municipality=dto.municipality.strip()
        )
        return self.repository.create(new_producer)

    def get_all_producers(self) -> List[ProducerModel]:
        """Recupera todos los productores registrados."""
        return self.repository.get_all()

    def get_producer_by_id(self, producer_id: int) -> ProducerModel:
        """Recupera un productor específico por su ID o lanza ProducerNotFoundException."""
        producer = self.repository.get_by_id(producer_id)
        if not producer:
            raise ProducerNotFoundException(producer_id)
        return producer