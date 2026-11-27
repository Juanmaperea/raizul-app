"""
Módulo de Excepciones Personalizadas del Dominio y Manejo Centralizado de Errores.
Transforma excepciones de negocio en respuestas HTTP estandarizadas.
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


async def producer_already_exists_handler(request: Request, exc: ProducerAlreadyExistsException) -> JSONResponse:
    """Manejador global de excepción para documentos duplicados (HTTP 409)."""
    return JSONResponse(
        status_code=status.HTTP_409_CONFLICT,
        content={"detail": exc.message}
    )


async def producer_not_found_handler(request: Request, exc: ProducerNotFoundException) -> JSONResponse:
    """Manejador global de excepción para productor no encontrado (HTTP 404)."""
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content={"detail": exc.message}
    )