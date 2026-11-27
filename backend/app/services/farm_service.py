"""
Capa de Lógica de Negocio (Service Layer) para la Gestión de Fincas.
Orquesta la verificación de existencias del productor, validación de cardinalidad 1:1,
procesamiento geoespacial en el servidor y conversión a respuestas GeoJSON Feature.
"""
from typing import Any, Dict
from sqlalchemy.orm import Session

from app.repositories.producer_repository import ProducerRepository
from app.repositories.farm_repository import FarmRepository
from app.models.farm import FarmModel
from app.services.spatial_service import SpatialValidationService
from app.schemas.farm import GeoJSONFeatureResponseDTO, GeoJSONPropertiesDTO
from app.core.exceptions import (
    ProducerNotFoundException,
    FarmAlreadyExistsException,
    FarmNotFoundException
)


class FarmService:
    def __init__(self, db: Session):
        self.db = db
        self.producer_repo = ProducerRepository(db)
        self.farm_repo = FarmRepository(db)

    def upload_farm(self, producer_id: int, file_bytes: bytes) -> GeoJSONFeatureResponseDTO:
        """
        Carga y procesa un archivo GeoJSON para asociar una finca a un productor.

        1. Verifica que el productor exista (HTTP 404 si no existe).
        2. Verifica que el productor no tenga ya una finca asociada (HTTP 409 si ya existe).
        3. Valida la geometría y estructura mediante SpatialValidationService (HTTP 422 si es inválido).
        4. Calcula el área en hectáreas en el servidor (EPSG:9377).
        5. Persiste la finca en PostgreSQL con geometría JSONB.
        6. Devuelve la respuesta estructurada como GeoJSON Feature.
        """
        # 1. Verificar existencia del productor
        producer = self.producer_repo.get_by_id(producer_id)
        if not producer:
            raise ProducerNotFoundException(producer_id)

        # 2. Verificar cardinalidad 1:1 (un productor solo puede tener una finca)
        existing_farm = self.farm_repo.get_by_producer_id(producer_id)
        if existing_farm:
            raise FarmAlreadyExistsException(producer_id)

        # 3 y 4. Validar GeoJSON y calcular superficie predial en hectáreas
        polygon_dict, farm_name, area_ha = SpatialValidationService.validate_and_compute_area(file_bytes)

        # 5. Guardar la finca en base de datos
        new_farm = FarmModel(
            producer_id=producer_id,
            name=farm_name,
            geometry=polygon_dict,
            area_ha=area_ha
        )
        saved_farm = self.farm_repo.create(new_farm)

        # 6. Retornar DTO formateado como GeoJSON Feature
        return GeoJSONFeatureResponseDTO(
            type="Feature",
            properties=GeoJSONPropertiesDTO(
                name=saved_farm.name,
                area_ha=float(saved_farm.area_ha)
            ),
            geometry=saved_farm.geometry
        )

    def get_farm_by_producer(self, producer_id: int) -> GeoJSONFeatureResponseDTO:
        """
        Recupera la finca asociada a un productor y la retorna en formato GeoJSON Feature.

        1. Verifica que el productor exista (HTTP 404 si no existe).
        2. Verifica que la finca exista para dicho productor (HTTP 404 si no existe).
        3. Devuelve el objeto estructurado como GeoJSON Feature con name y area_ha en properties.
        """
        # 1. Verificar existencia del productor
        producer = self.producer_repo.get_by_id(producer_id)
        if not producer:
            raise ProducerNotFoundException(producer_id)

        # 2. Verificar existencia de la finca
        farm = self.farm_repo.get_by_producer_id(producer_id)
        if not farm:
            raise FarmNotFoundException(producer_id)

        # 3. Retornar DTO formateado como GeoJSON Feature
        return GeoJSONFeatureResponseDTO(
            type="Feature",
            properties=GeoJSONPropertiesDTO(
                name=farm.name,
                area_ha=float(farm.area_ha)
            ),
            geometry=farm.geometry
        )
