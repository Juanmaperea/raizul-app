"""
Modelo de Persistencia ORM para la Entidad Producer (Productor de Cacao).
Cumple con la especificación de SQLAlchemy 2.x.
"""
from datetime import datetime
from typing import TYPE_CHECKING, Optional
from sqlalchemy import String, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base

if TYPE_CHECKING:
    from app.models.farm import FarmModel


class ProducerModel(Base):
    __tablename__ = "producers"

    id: Mapped[int] = mapped_column(
        primary_key=True,
        index=True,
        autoincrement=True
    )
    document_number: Mapped[str] = mapped_column(
        String(20),
        unique=True,
        nullable=False,
        index=True
    )
    full_name: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )
    municipality: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    # Relación 1:1 estricta con FarmModel (uselist=False garantiza la cardinalidad)
    farm: Mapped[Optional["FarmModel"]] = relationship(
        "FarmModel",
        back_populates="producer",
        uselist=False,
        cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<ProducerModel(id={self.id}, document_number='{self.document_number}', full_name='{self.full_name}')>"