from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.models.payment_method import PaymentMethodStatus, PaymentMethodType


class PaymentMethodCreate(BaseModel):
    type: PaymentMethodType
    alias: str = Field(min_length=1, max_length=120)
    institution: str = Field(min_length=1, max_length=120)
    currency: str = Field(min_length=3, max_length=3, description="ISO 4217 code, e.g. MXN")
    identifier: str = Field(
        min_length=4, max_length=64, description="Sensitive: card / account / CLABE number"
    )

    @field_validator("currency")
    @classmethod
    def upper_currency(cls, v: str) -> str:
        return v.upper()

    @field_validator("identifier")
    @classmethod
    def strip_identifier(cls, v: str) -> str:
        cleaned = v.replace(" ", "").replace("-", "")
        if not cleaned.isalnum():
            raise ValueError("identifier must be alphanumeric")
        return cleaned


class PaymentMethodUpdateStatus(BaseModel):
    status: PaymentMethodStatus

    @field_validator("status")
    @classmethod
    def not_deleted(cls, v: PaymentMethodStatus) -> PaymentMethodStatus:
        if v == PaymentMethodStatus.DELETED:
            raise ValueError("use the delete endpoint to remove a payment method")
        return v


class PaymentMethodOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    type: PaymentMethodType
    alias: str
    institution: str
    currency: str
    identifier_masked: str
    status: PaymentMethodStatus
    created_at: datetime
    updated_at: datetime


class PaymentMethodList(BaseModel):
    items: list[PaymentMethodOut]
    total: int
    page: int
    page_size: int
