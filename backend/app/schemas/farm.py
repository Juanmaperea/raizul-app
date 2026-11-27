"""
Esquemas DTO Pydantic v2 para la Entidad Farm y respuestas GeoJSON.
"""
from typing import Any, Dict
from pydantic import BaseModel, Field, ConfigDict


class FarmBaseDTO(BaseModel):
    name: str = Field(
        ...,
        min_length=2,
        max_length=100,
        description="Nombre predial de la finca"
    )


class FarmCreateDTO(FarmBaseDTO):
    """Esquema de Entrada para cargar una finca asociada a un productor."""
    geometry: Dict[str, Any] = Field(
        ...,
        description="Objeto GeoJSON de la geometría (Polygon)"
    )


class FarmResponseDTO(FarmBaseDTO):
    """Esquema de Salida relacional de la finca."""
    id: int
    producer_id: int
    area_ha: float
    geometry: Dict[str, Any]

    model_config = ConfigDict(from_attributes=True)


class GeoJSONPropertiesDTO(BaseModel):
    name: str
    area_ha: float


class GeoJSONFeatureResponseDTO(BaseModel):
    """
    Esquema de Salida formateado según la especificación OGC GeoJSON Feature.
    Requerido para la respuesta de los endpoints de carga y consulta de fincas.
    """
    type: str = Field(default="Feature")
    properties: GeoJSONPropertiesDTO
    geometry: Dict[str, Any]