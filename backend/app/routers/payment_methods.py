from fastapi import APIRouter, Depends, Query, Request, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_client_ip, get_current_user
from app.models.payment_method import PaymentMethodStatus, PaymentMethodType
from app.models.user import User
from app.schemas.payment_method import (
    PaymentMethodCreate,
    PaymentMethodList,
    PaymentMethodOut,
    PaymentMethodUpdateStatus,
)
from app.services import payment_method_service as svc

router = APIRouter(prefix="/payment-methods", tags=["payment-methods"])


@router.post("", response_model=PaymentMethodOut, status_code=status.HTTP_201_CREATED)
def create_payment_method(
    data: PaymentMethodCreate,
    request: Request,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    return svc.create(db, user.id, data, ip=get_client_ip(request))


@router.get("", response_model=PaymentMethodList)
def list_payment_methods(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status_filter: PaymentMethodStatus | None = Query(None, alias="status"),
    type_filter: PaymentMethodType | None = Query(None, alias="type"),
):
    items, total = svc.list_for_user(
        db,
        user.id,
        page=page,
        page_size=page_size,
        status_filter=status_filter,
        type_filter=type_filter,
    )
    return PaymentMethodList(items=items, total=total, page=page, page_size=page_size)


@router.get("/{pm_id}", response_model=PaymentMethodOut)
def get_payment_method(
    pm_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    return svc.get(db, user.id, pm_id)


@router.patch("/{pm_id}/status", response_model=PaymentMethodOut)
def update_status(
    pm_id: int,
    data: PaymentMethodUpdateStatus,
    request: Request,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    return svc.set_status(db, user.id, pm_id, data.status, ip=get_client_ip(request))


@router.delete("/{pm_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_payment_method(
    pm_id: int,
    request: Request,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    svc.soft_delete(db, user.id, pm_id, ip=get_client_ip(request))
