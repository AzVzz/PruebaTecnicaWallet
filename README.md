# Wallet — Métodos de pago seguros

Aplicación web tipo *wallet* que permite a una persona crear una cuenta, iniciar
sesión y administrar sus métodos de pago (tarjeta, cuenta bancaria, CLABE, etc.)
de forma segura, con cifrado de datos sensibles y trazabilidad de operaciones.

## Stack
Backend: Python, FastAPI, SQLAlchemy 2, Alembic
Frontend: JavaScript, React 18, Vite, React Router
Base de datos: MariaDB (SQL) + phpMyAdmin
Auth: JWT en cookie `httpOnly` (OAuth2-style)
Infra: Docker Compose

## Arquitectura
Separación por capas en el backend:

```
backend/app
├── routers/        # Endpoints HTTP (auth, payment_methods)
├── services/       # Lógica de negocio + reglas (duplicados, ownership, auditoría)
├── schemas/        # Validación y serialización (Pydantic)
├── models/         # ORM (User, PaymentMethod, AuditLog)
├── core/security.py# Hash de contraseñas, JWT, cifrado Fernet, masking
├── dependencies.py # Autenticación / usuario actual
├── config.py       # Configuración por ambiente (.env)
└── database.py     # Engine y sesión
```

## Seguridad y privacidad

- **Contraseñas**: hasheadas con bcrypt (nunca se almacenan ni devuelven en claro).
- **Datos sensibles** (número de tarjeta / cuenta / CLABE):
  - Se almacenan **cifrados** con Fernet (AES-128) usando `ENCRYPTION_KEY`.
  - La API **solo expone una versión enmascarada** (`************1234`).
  - El número en claro nunca sale del backend.
- **Prevención de duplicados**: se guarda un *fingerprint* HMAC-SHA256 del
  identificador y existe una restricción única `(user_id, fingerprint)`, lo que
  permite detectar duplicados sin indexar el dato sensible en claro.
- **Aislamiento por usuario**: cada operación valida la propiedad del recurso
  (un usuario no puede ver ni modificar métodos de otro → responde 404).
- **Sesión**: JWT firmado, transportado en cookie `httpOnly`/`SameSite=Lax`.
- **Trazabilidad**: cada operación relevante (registro, login, logout, alta,
  cambio de estatus y borrado de método) queda registrada en `audit_logs`.

## Modelo de datos

- **users**: `id`, `email` (único), `full_name`, `hashed_password`, `created_at`.
- **payment_methods**: `id`, `user_id`, `type`, `alias`, `institution`,
  `currency`, `identifier_encrypted`, `identifier_masked`,
  `identifier_fingerprint`, `status` (`active`/`inactive`/`deleted`),
  timestamps y `deleted_at` (**soft delete**).
- **audit_logs**: `id`, `user_id`, `action`, `entity`, `entity_id`, `detail`,
  `ip_address`, `created_at`.

## Cómo levantar el proyecto

### Opción A — Docker (recomendada)

Requisitos: Docker + Docker Compose.

```bash
cp .env.example .env          # ajusta secretos si quieres
docker compose up --build
```

Servicios disponibles:

Frontend: http://localhost:5173
API (docs): http://localhost:8000/docs
phpMyAdmin: http://localhost:8080

Las migraciones de Alembic se ejecutan automáticamente al iniciar el backend.

### Opción B — Local sin Docker

**Backend** (requiere una MariaDB/MySQL corriendo):

```bash
cd backend
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                                 # ajusta DATABASE_URL
alembic upgrade head
uvicorn app.main:app --reload
```

**Frontend**:

```bash
cd frontend
cp .env.example .env
npm install
npm run dev
```

## Migraciones

```bash
cd backend
alembic upgrade head           # aplicar
alembic downgrade -1           # revertir última
alembic revision --autogenerate -m "mensaje"   # nueva migración
```

## Pruebas

Tests automatizados con pytest (usan SQLite en memoria, sin dependencias externas):

```bash
cd backend
pip install -r requirements.txt
pytest -v
```

Cubren: registro, login, duplicados de email, sesión/logout, alta y
enmascaramiento de métodos, prevención de duplicados, paginación, filtros,
desactivación, soft delete y aislamiento entre usuarios.

## API (resumen)

| Método | Endpoint                          | Descripción                          |
|--------|-----------------------------------|--------------------------------------|
| POST   | `/api/auth/register`              | Registro de usuario                  |
| POST   | `/api/auth/login`                 | Inicio de sesión                     |
| POST   | `/api/auth/logout`                | Cierre de sesión                     |
| GET    | `/api/auth/me`                    | Perfil del usuario autenticado       |
| POST   | `/api/payment-methods`            | Alta de método de pago               |
| GET    | `/api/payment-methods`            | Listado (paginado, filtros)          |
| GET    | `/api/payment-methods/{id}`       | Detalle                              |
| PATCH  | `/api/payment-methods/{id}/status`| Activar / desactivar                 |
| DELETE | `/api/payment-methods/{id}`       | Eliminación (soft delete)            |

Documentación interactiva (OpenAPI/Swagger) en `http://localhost:8000/docs`.

## Variables de entorno

Ver [`.env.example`](.env.example). Para generar una clave de cifrado nueva:

```bash
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```
