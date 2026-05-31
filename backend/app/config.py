from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Configuración de la aplicación cargada desde variables de entorno."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # Aplicación
    app_name: str = "Wallet API"
    environment: str = "development"
    debug: bool = True

    # Base de datos
    database_url: str = "mysql+pymysql://wallet:wallet@localhost:3306/wallet"

    # Autenticación / JWT
    secret_key: str = "change-me-in-production"
    access_token_expire_minutes: int = 60
    jwt_algorithm: str = "HS256"

    # Clave de cifrado para datos sensibles (Fernet, base64 urlsafe de 32 bytes)
    encryption_key: str = "k8b1H1zj0p7N3dQ2wYxV5sT8uR4eA6cF9gK0lM2nB3o="

    # CORS
    frontend_origin: str = "http://localhost:5173"

    # Cookie
    cookie_secure: bool = False
    cookie_name: str = "wallet_access_token"


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
