import enum
from datetime import datetime

from sqlalchemy import (
    DateTime,
    Enum,
    ForeignKey,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class PaymentMethodType(str, enum.Enum):
    CARD = "card"
    BANK_ACCOUNT = "bank_account"
    CLABE = "clabe"
    OTHER = "other"


class PaymentMethodStatus(str, enum.Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    DELETED = "deleted"


class PaymentMethod(Base):
    __tablename__ = "payment_methods"
    __table_args__ = (
        # Evita identificadores duplicados para el mismo usuario (los soft-deleted se
        # manejan en la capa de servicio; el fingerprint mantiene el texto plano fuera del índice).
        UniqueConstraint("user_id", "identifier_fingerprint", name="uq_user_identifier"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)

    type: Mapped[PaymentMethodType] = mapped_column(Enum(PaymentMethodType), nullable=False)
    alias: Mapped[str] = mapped_column(String(120), nullable=False)
    institution: Mapped[str] = mapped_column(String(120), nullable=False)
    currency: Mapped[str] = mapped_column(String(3), nullable=False)

    # Sensible: se guarda cifrado, nunca se devuelve en texto plano.
    identifier_encrypted: Mapped[str] = mapped_column(Text, nullable=False)
    # Versión enmascarada segura para mostrar (p. ej. ************1234).
    identifier_masked: Mapped[str] = mapped_column(String(64), nullable=False)
    # Hash determinista con clave para detectar duplicados.
    identifier_fingerprint: Mapped[str] = mapped_column(String(64), nullable=False, index=True)

    status: Mapped[PaymentMethodStatus] = mapped_column(
        Enum(PaymentMethodStatus), default=PaymentMethodStatus.ACTIVE, nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now()
    )
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    owner: Mapped["User"] = relationship(back_populates="payment_methods")  # noqa: F821
