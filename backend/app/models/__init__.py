"""
Paquete de Modelos ORM de SQLAlchemy.
Exporta todas las entidades para que Alembic las detecte al autogenerar migraciones.
"""
from app.models.producer import ProducerModel
from app.models.farm import FarmModel

__all__ = ["ProducerModel", "FarmModel"]