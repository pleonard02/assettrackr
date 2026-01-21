from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

ROLE_HR = "HR"
ROLE_IT = "IT"

class AuthorizationError(Exception):
    """Raised when a user lacks permission to perform an action."""

def get_user_roles(db, user_id: str) -> set[str]:
    rows = db.execute(
        "SELECT role FROM user_roles WHERE user_id = ?",
        (user_id,),
    ).fetchall()
    return {r["role"] for r in rows}

def audit_log(
        db,
        *, 
        actor_user_id: str,
        action: str, 
        target:str | None,
        success: bool,
        reason: str | None = None,
    ) -> None:
    db.execute(
        """
        INSERT INTO audit_log (ts, actor_used_id, action, target, success,reason)
        VALUES (?,?,?,?,?,?)
        """,
        (
            datetime.now().isoformat(timespec="seconds"),
            actor_user_id,
            action,
            target,
            1 if success else 0,
            reason,
        ),
    )

def require_role(
    db,
    *,
    actor_user_id: str,
    required_role: str,
    action: str,
    target: str | None = None,
) -> None:
    roles = get_user_roles(db, actor_user_id)

    if required_role not in roles:
        reason = f"Missing role '{required_role}'"
        audit_log(
            db,
            actor_user_id=actor_user_id,
            action=action,
            target=target,
            success=False,
            reason=reason,
        )
        raise AuthorizationError(f"Access denied: {reason}")

    audit_log(
        db,
        actor_user_id=actor_user_id,
        action=action,
        target=target,
        success=True,
        reason=None,
    )