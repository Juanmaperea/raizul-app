"""
Esquemas DTO Pydantic v2 para la Entidad Producer.
Separación estricta entre esquemas de entrada (Request) y salida (Response).
"""
from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict


class ProducerBaseDTO(BaseModel):
    document_number: str = Field(
        ...,
        min_length=3,
        max_length=20,
        description="Número de documento de identidad único del productor"
    )
    full_name: str = Field(
        ...,
        min_length=2,
        max_length=100,
        description="Nombres y apellidos completos del productor"
    )
    municipality: str = Field(
        ...,
        min_length=2,
        max_length=50,
        description="Municipio colombiano donde se ubica el predio"
    )


class ProducerCreateDTO(ProducerBaseDTO):
    """Esquema de Entrada para la creación de un productor (POST /producers)."""
    pass


class ProducerResponseDTO(ProducerBaseDTO):
    """Esquema de Salida para la devolución de un productor."""
    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
