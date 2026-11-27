"""
Router de API REST para la Gestión de Productores (POST/GET /producers).
"""
from typing import List
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.schemas.producer import ProducerCreateDTO, ProducerResponseDTO
from app.services.producer_service import ProducerService

router = APIRouter(prefix="/producers", tags=["Productores"])


@router.post(
    "",
    response_model=ProducerResponseDTO,
    status_code=status.HTTP_201_CREATED,
    summary="Registrar un nuevo productor de cacao",
    description="Crea un productor validando la unicidad del número de documento. Retorna HTTP 409 si ya existe."
)
def create_producer(
    producer_in: ProducerCreateDTO,
    db: Session = Depends(get_db)
):
    """
    Endpoint para crear un productor.
    - **document_number**: Documento único de identidad (3 a 20 caracteres).
    - **full_name**: Nombre completo.
    - **municipality**: Municipio de residencia.
    """
    service = ProducerService(db)
    created_producer = service.create_producer(producer_in)
    return created_producer


@router.get(
    "",
    response_model=List[ProducerResponseDTO],
    status_code=status.HTTP_200_OK,
    summary="Consultar el listado de productores registrados",
    description="Devuelve la lista completa de productores registrados en el sistema utilizando un DTO independiente."
)
def list_producers(
    db: Session = Depends(get_db)
):
    """
    Endpoint para listar todos los productores.
    Retorna una lista vacía `[]` con HTTP 200 si no existen registros.
    """
    service = ProducerService(db)
    return service.get_all_producers()