"""Staff seats and permissions.

The actor name is attribution, not authentication: Solarline runs on a
trusted host and records who claimed each action. While the staff
registry is empty the tool is in single-operator mode and every seat
is open; registering the first member (who must be an admin) locks the
registry permanently and seats become real.
"""

from __future__ import annotations

from solarline.errors import PermissionDeniedError
from solarline.store import Store

ROLES: dict[str, frozenset[str]] = {
    "admin": frozenset(
        {
            "read",
            "ops.write",
            "ops.manage",
            "commercial.write",
            "commercial.manage",
            "engineering.write",
            "engineering.manage",
            "finance.write",
            "finance.manage",
            "staff.manage",
        }
    ),
    "operations": frozenset({"read", "ops.write", "ops.manage", "engineering.write"}),
    "engineer": frozenset({"read", "engineering.write", "ops.write"}),
    "commercial": frozenset({"read", "commercial.write", "finance.write"}),
    "finance": frozenset({"read", "finance.write", "finance.manage", "commercial.write"}),
    "viewer": frozenset({"read"}),
}

ALL_PERMISSIONS = frozenset().union(*ROLES.values())


def registry_locked(store: Store) -> bool:
    if not store.table_exists("staff"):
        return False
    return store.count_rows("staff") > 0


def role_of(store: Store, actor: str) -> str | None:
    if not store.table_exists("staff"):
        return None
    row = store.fetch("staff", actor)
    if row is None or row["state"] != "active":
        return None
    return str(row["role"])


def permissions_of(store: Store, actor: str) -> frozenset[str]:
    if not registry_locked(store):
        return ALL_PERMISSIONS
    role = role_of(store, actor)
    if role is None:
        return frozenset()
    return ROLES.get(role, frozenset())


def authorize(store: Store, actor: str, permission: str) -> None:
    if permission not in permissions_of(store, actor):
        raise PermissionDeniedError(
            "permission_denied", f"actor {actor} lacks permission {permission}"
        )


def authorize_read(store: Store, actor: str | None) -> None:
    """Reads are open in single-operator mode, seated once locked."""
    if not registry_locked(store):
        return
    if actor is None:
        raise PermissionDeniedError(
            "permission_denied", "an actor with the read seat is required"
        )
    authorize(store, actor, "read")
