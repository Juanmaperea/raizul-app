"""
Módulo de Excepciones Personalizadas del Dominio y Manejo Centralizado de Errores.
Transforma excepciones de negocio y de validación espacial en respuestas HTTP estandarizadas.
"""
from fastapi import Request, status
from fastapi.responses import JSONResponse


class ProducerAlreadyExistsException(Exception):
    """Excepción lanzada cuando se intenta registrar un productor con un documento duplicado."""
    def __init__(self, document_number: str):
        self.document_number = document_number
        self.message = f"MSG_ERR_001: El número de documento '{document_number}' ya se encuentra registrado."
        super().__init__(self.message)


class ProducerNotFoundException(Exception):
    """Excepción lanzada cuando no se encuentra un productor solicitado por su ID."""
    def __init__(self, producer_id: int):
        self.producer_id = producer_id
        self.message = f"MSG_ERR_002: No se encontró el productor con ID {producer_id}."
        super().__init__(self.message)


class FarmAlreadyExistsException(Exception):
    """Excepción lanzada cuando un productor intenta registrar una segunda finca (Relación 1:1)."""
    def __init__(self, producer_id: int):
        self.producer_id = producer_id
        self.message = f"MSG_ERR_003: El productor con ID {producer_id} ya tiene una finca registrada."
        super().__init__(self.message)


class FarmNotFoundException(Exception):
    """Excepción lanzada cuando no existe una finca asociada al productor."""
    def __init__(self, producer_id: int):
        self.producer_id = producer_id
        self.message = f"MSG_ERR_004: No se encontró ninguna finca asociada al productor con ID {producer_id}."
        super().__init__(self.message)


class InvalidGeoJSONException(Exception):
    """
    Excepción lanzada cuando un archivo o estructura GeoJSON falla alguna de las
    validaciones de formato, topología, límites geográficos o tipo de geometría.
    Retorna respuesta HTTP 422 Unprocessable Entity.
    """
    def __init__(self, message: str):
        self.message = message
        super().__init__(self.message)


async def producer_already_exists_handler(request: Request, exc: ProducerAlreadyExistsException) -> JSONResponse:
    """Manejador global para documento duplicado (HTTP 409 Conflict)."""
    return JSONResponse(
        status_code=status.HTTP_409_CONFLICT,
        content={"detail": exc.message}
    )


async def producer_not_found_handler(request: Request, exc: ProducerNotFoundException) -> JSONResponse:
    """Manejador global para productor no encontrado (HTTP 404 Not Found)."""
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content={"detail": exc.message}
    )


async def farm_already_exists_handler(request: Request, exc: FarmAlreadyExistsException) -> JSONResponse:
    """Manejador global para finca duplicada en relación 1:1 (HTTP 409 Conflict)."""
    return JSONResponse(
        status_code=status.HTTP_409_CONFLICT,
        content={"detail": exc.message}
    )


async def farm_not_found_handler(request: Request, exc: FarmNotFoundException) -> JSONResponse:
    """Manejador global para finca no encontrada (HTTP 404 Not Found)."""
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content={"detail": exc.message}
    )


async def invalid_geojson_handler(request: Request, exc: InvalidGeoJSONException) -> JSONResponse:
    """Manejador global para errores de validación GeoJSON (HTTP 422 Unprocessable Entity)."""
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={"detail": exc.message}
    )