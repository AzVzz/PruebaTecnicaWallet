from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.routers import auth, payment_methods

app = FastAPI(
    title=settings.app_name,
    description="Libreta de contactos de pago.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_origin],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api")
app.include_router(payment_methods.router, prefix="/api")


@app.get("/api/health", tags=["health"])
def health():
    return {"status": "ok", "environment": settings.environment}
