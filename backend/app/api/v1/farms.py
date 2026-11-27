"""
Router de API REST para la Gestión de Fincas Cacaoteras (POST/GET /producers/{id}/farm).
"""
from fastapi import APIRouter, Depends, File, UploadFile, status
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.schemas.farm import GeoJSONFeatureResponseDTO
from app.services.farm_service import FarmService
from app.core.exceptions import InvalidGeoJSONException

router = APIRouter(prefix="/producers", tags=["Fincas"])


@router.post(
    "/{producer_id}/farm",
    response_model=GeoJSONFeatureResponseDTO,
    status_code=status.HTTP_201_CREATED,
    summary="Cargar y asociar la finca de un productor (GeoJSON)",
    description="Recibe un archivo GeoJSON, valida su topología, calcula el área en hectáreas en el servidor y la guarda en JSONB."
)
async def upload_farm(
    producer_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """
    Endpoint para cargar la finca de un productor.
    - **producer_id**: ID del productor registrado.
    - **file**: Archivo .geojson (Polygon, Feature o FeatureCollection).
    """
    file_bytes = await file.read()
    if not file_bytes:
        raise InvalidGeoJSONException("MSG_VAL_000: El archivo subido se encuentra vacío.")

    service = FarmService(db)
    return service.upload_farm(producer_id=producer_id, file_bytes=file_bytes)


@router.get(
    "/{producer_id}/farm",
    response_model=GeoJSONFeatureResponseDTO,
    status_code=status.HTTP_200_OK,
    summary="Consultar la finca de un productor en formato GeoJSON Feature",
    description="Recupera la finca del productor y la devuelve estructurada como un objeto Feature GeoJSON con name y area_ha."
)
def get_farm(
    producer_id: int,
    db: Session = Depends(get_db)
):
    """
    Endpoint para consultar la finca de un productor.
    - **producer_id**: ID del productor.
    - Retorna HTTP 404 si el productor no existe o si no tiene finca registrada.
    """
    service = FarmService(db)
    return service.get_farm_by_producer(producer_id=producer_id)
