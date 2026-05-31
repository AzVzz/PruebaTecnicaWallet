from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import hash_password, verify_password
from app.models.user import User
from app.schemas.user import UserCreate
from app.services import audit_service


def get_user_by_email(db: Session, email: str) -> User | None:
    return db.scalar(select(User).where(User.email == email))


def register_user(db: Session, data: UserCreate, *, ip: str | None = None) -> User:
    if get_user_by_email(db, data.email):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A user with this email already exists",
        )
    user = User(
        email=data.email,
        full_name=data.full_name,
        hashed_password=hash_password(data.password),
    )
    db.add(user)
    db.flush()  # asigna user.id antes de la auditoría
    audit_service.record(
        db, action="user.register", entity="user", user_id=user.id, entity_id=user.id, ip_address=ip
    )
    db.commit()
    db.refresh(user)
    return user


def authenticate(db: Session, email: str, password: str, *, ip: str | None = None) -> User:
    user = get_user_by_email(db, email)
    if not user or not verify_password(password, user.hashed_password):
        # No revelar si el correo existe o no.
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
        )
    audit_service.record(
        db, action="user.login", entity="user", user_id=user.id, entity_id=user.id, ip_address=ip
    )
    db.commit()
    return user
