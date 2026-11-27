"""
Modelo de Persistencia ORM para la Entidad Farm (Finca Cacaotera).
Almacena la geometría en una columna tipo JSONB y el área en hectáreas.
"""
from typing import TYPE_CHECKING, Any, Dict
from sqlalchemy import String, Numeric, ForeignKey, CheckConstraint, JSON
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base

if TYPE_CHECKING:
    from app.models.producer import ProducerModel

# Compatibilidad de JSONB con dialectos que no lo soportan de forma nativa (ej. SQLite en pruebas)
JSONB_TYPE = JSONB().with_variant(JSON(), "sqlite")


class FarmModel(Base):
    __tablename__ = "farms"

    id: Mapped[int] = mapped_column(
        primary_key=True,
        index=True,
        autoincrement=True
    )
    producer_id: Mapped[int] = mapped_column(
        ForeignKey("producers.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
        index=True
    )
    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )
    geometry: Mapped[Dict[str, Any]] = mapped_column(
        JSONB_TYPE,
        nullable=False
    )
    area_ha: Mapped[float] = mapped_column(
        Numeric(10, 4),
        nullable=False
    )

    # Restricción estándar de valor positivo para area_ha
    __table_args__ = (
        CheckConstraint("area_ha > 0", name="chk_farms_area_ha_positive"),
    )

    # Relación bidireccional 1:1 con Productor
    producer: Mapped["ProducerModel"] = relationship(
        "ProducerModel",
        back_populates="farm"
    )

    def __repr__(self) -> str:
        return f"<FarmModel(id={self.id}, name='{self.name}', area_ha={self.area_ha})>"