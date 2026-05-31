"""Primitivas de seguridad: hash de contraseñas, tokens JWT y cifrado de datos sensibles."""

import hashlib
import hmac
from datetime import datetime, timedelta, timezone

from cryptography.fernet import Fernet
from jose import JWTError, jwt
from passlib.context import CryptContext

from app.config import settings

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
_fernet = Fernet(settings.encryption_key.encode())


# ---------------------------------------------------------------------------
# Contraseñas
# ---------------------------------------------------------------------------
def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)


# ---------------------------------------------------------------------------
# JWT
# ---------------------------------------------------------------------------
def create_access_token(subject: str) -> str:
    expire = datetime.now(timezone.utc) + timedelta(minutes=settings.access_token_expire_minutes)
    payload = {"sub": subject, "exp": expire, "iat": datetime.now(timezone.utc)}
    return jwt.encode(payload, settings.secret_key, algorithm=settings.jwt_algorithm)


def decode_access_token(token: str) -> str | None:
    """Devuelve el subject (id de usuario) si el token es válido, si no None."""
    try:
        payload = jwt.decode(token, settings.secret_key, algorithms=[settings.jwt_algorithm])
        return payload.get("sub")
    except JWTError:
        return None


# ---------------------------------------------------------------------------
# Cifrado de datos sensibles (reversible) + hash determinista (búsqueda)
# ---------------------------------------------------------------------------
def encrypt_value(value: str) -> str:
    """Cifra un valor sensible (p. ej. número de tarjeta) para almacenarlo en reposo."""
    return _fernet.encrypt(value.encode()).decode()


def decrypt_value(token: str) -> str:
    """Descifra un valor previamente cifrado."""
    return _fernet.decrypt(token.encode()).decode()


def fingerprint(value: str) -> str:
    """Hash determinista con clave para detectar duplicados sin guardar el texto plano.

    Usa HMAC-SHA256 con el secreto de la app, de modo que identificadores iguales
    generan el mismo fingerprint, permitiendo una restricción única sin exponer el
    valor original.
    """
    return hmac.new(
        settings.secret_key.encode(), value.encode(), hashlib.sha256
    ).hexdigest()


def mask_identifier(value: str) -> str:
    """Devuelve una representación enmascarada mostrando solo los últimos 4 caracteres."""
    cleaned = value.replace(" ", "").replace("-", "")
    if len(cleaned) <= 4:
        return "*" * len(cleaned)
    return f"{'*' * (len(cleaned) - 4)}{cleaned[-4:]}"
