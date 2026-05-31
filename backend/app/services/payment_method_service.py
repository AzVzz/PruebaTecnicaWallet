from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.security import encrypt_value, fingerprint, mask_identifier
from app.models.payment_method import (
    PaymentMethod,
    PaymentMethodStatus,
    PaymentMethodType,
)
from app.schemas.payment_method import PaymentMethodCreate
from app.services import audit_service


def _get_owned_or_404(db: Session, user_id: int, pm_id: int) -> PaymentMethod:
    pm = db.scalar(
        select(PaymentMethod).where(
            PaymentMethod.id == pm_id,
            PaymentMethod.user_id == user_id,
            PaymentMethod.status != PaymentMethodStatus.DELETED,
        )
    )
    if not pm:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Payment method not found")
    return pm


def create(
    db: Session, user_id: int, data: PaymentMethodCreate, *, ip: str | None = None
) -> PaymentMethod:
    fp = fingerprint(data.identifier)
    existing = db.scalar(
        select(PaymentMethod).where(
            PaymentMethod.user_id == user_id,
            PaymentMethod.identifier_fingerprint == fp,
            PaymentMethod.status != PaymentMethodStatus.DELETED,
        )
    )
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This payment method is already registered",
        )

    pm = PaymentMethod(
        user_id=user_id,
        type=data.type,
        alias=data.alias,
        institution=data.institution,
        currency=data.currency,
        identifier_encrypted=encrypt_value(data.identifier),
        identifier_masked=mask_identifier(data.identifier),
        identifier_fingerprint=fp,
        status=PaymentMethodStatus.ACTIVE,
    )
    db.add(pm)
    db.flush()
    audit_service.record(
        db,
        action="payment_method.create",
        entity="payment_method",
        user_id=user_id,
        entity_id=pm.id,
        detail=f"type={data.type.value}",
        ip_address=ip,
    )
    db.commit()
    db.refresh(pm)
    return pm


def list_for_user(
    db: Session,
    user_id: int,
    *,
    page: int = 1,
    page_size: int = 20,
    status_filter: PaymentMethodStatus | None = None,
    type_filter: PaymentMethodType | None = None,
) -> tuple[list[PaymentMethod], int]:
    conditions = [
        PaymentMethod.user_id == user_id,
        PaymentMethod.status != PaymentMethodStatus.DELETED,
    ]
    if status_filter:
        conditions.append(PaymentMethod.status == status_filter)
    if type_filter:
        conditions.append(PaymentMethod.type == type_filter)

    total = db.scalar(select(func.count()).select_from(PaymentMethod).where(*conditions)) or 0
    items = list(
        db.scalars(
            select(PaymentMethod)
            .where(*conditions)
            .order_by(PaymentMethod.created_at.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
        )
    )
    return items, total


def get(db: Session, user_id: int, pm_id: int) -> PaymentMethod:
    return _get_owned_or_404(db, user_id, pm_id)


def set_status(
    db: Session, user_id: int, pm_id: int, new_status: PaymentMethodStatus, *, ip: str | None = None
) -> PaymentMethod:
    pm = _get_owned_or_404(db, user_id, pm_id)
    pm.status = new_status
    audit_service.record(
        db,
        action="payment_method.update_status",
        entity="payment_method",
        user_id=user_id,
        entity_id=pm.id,
        detail=f"status={new_status.value}",
        ip_address=ip,
    )
    db.commit()
    db.refresh(pm)
    return pm


def soft_delete(db: Session, user_id: int, pm_id: int, *, ip: str | None = None) -> None:
    from datetime import datetime, timezone

    pm = _get_owned_or_404(db, user_id, pm_id)
    pm.status = PaymentMethodStatus.DELETED
    pm.deleted_at = datetime.now(timezone.utc)
    # Libera el fingerprint para que el mismo identificador pueda registrarse de nuevo
    # más adelante sin chocar con la restricción única (user_id, fingerprint).
    pm.identifier_fingerprint = f"deleted:{pm.id}"
    audit_service.record(
        db,
        action="payment_method.delete",
        entity="payment_method",
        user_id=user_id,
        entity_id=pm.id,
        ip_address=ip,
    )
    db.commit()
