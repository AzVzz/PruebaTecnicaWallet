from sqlalchemy.orm import Session

from app.models.audit_log import AuditLog


def record(
    db: Session,
    *,
    action: str,
    entity: str,
    user_id: int | None = None,
    entity_id: str | int | None = None,
    detail: str | None = None,
    ip_address: str | None = None,
) -> AuditLog:
    """Guarda un registro de trazabilidad. El llamador es responsable de hacer commit."""
    log = AuditLog(
        user_id=user_id,
        action=action,
        entity=entity,
        entity_id=str(entity_id) if entity_id is not None else None,
        detail=detail,
        ip_address=ip_address,
    )
    db.add(log)
    return log
