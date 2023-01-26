"""People and places: staff seats, customers and installation sites."""

from __future__ import annotations

from solarline.declarations import Entity, cents, enum, integer, ref, text
from solarline.engine import Catalog
from solarline.errors import RefusalError
from solarline.store import Row, Store

STAFF = Entity(
    name="staff",
    fields=(
        text("full_name"),
        enum("role", ("admin", "operations", "engineer", "commercial", "finance", "viewer")),
        text("email", unique=True),
    ),
    states=("active", "suspended", "left"),
    transitions={
        "active": ("suspended", "left"),
        "suspended": ("active", "left"),
        "left": (),
    },
    create_permission="staff.manage",
    update_permission="staff.manage",
    manage_permission="staff.manage",
    summary_fields=("full_name", "role"),
)

CUSTOMER = Entity(
    name="customer",
    fields=(
        text("name"),
        enum("kind", ("residential", "commercial", "industrial", "utility")),
        text("email", unique=True),
        text("phone", required=False),
        cents("credit_limit_cents", minimum=0),
    ),
    states=("prospect", "active", "on_hold", "closed"),
    transitions={
        "prospect": ("active", "closed"),
        "active": ("on_hold", "closed"),
        "on_hold": ("active", "closed"),
        "closed": (),
    },
    create_permission="commercial.write",
    update_permission="commercial.write",
    manage_permission="commercial.manage",
    summary_fields=("name", "kind"),
)

SITE = Entity(
    name="site",
    fields=(
        ref("customer_id", "customer"),
        text("address"),
        integer("latitude_microdeg", minimum=-90_000_000, maximum=90_000_000),
        integer("longitude_microdeg", minimum=-180_000_000, maximum=180_000_000),
        enum("mounting", ("roof", "ground", "carport", "facade", "floating")),
        integer("usable_area_m2", minimum=1),
        text("grid_region"),
    ),
    states=(
        "registered",
        "surveyed",
        "designed",
        "installing",
        "commissioned",
        "operating",
        "decommissioned",
        "cancelled",
    ),
    transitions={
        "registered": ("surveyed", "cancelled"),
        "surveyed": ("designed", "cancelled"),
        "designed": ("installing", "cancelled"),
        "installing": ("commissioned", "cancelled"),
        "commissioned": ("operating",),
        "operating": ("decommissioned",),
        "decommissioned": (),
        "cancelled": (),
    },
    create_permission="ops.write",
    update_permission="ops.write",
    manage_permission="ops.manage",
    readonly_fields=("customer_id",),
    summary_fields=("address", "mounting", "grid_region"),
)


def _first_staff_must_be_admin(store: Store, entity: Entity, row: Row, actor: str) -> None:
    """Bootstrap rule: the registry locks on an admin, never a viewer."""
    if store.count_rows("staff") == 0 and row["role"] != "admin":
        raise RefusalError(
            "bootstrap_admin", "the first staff member must have the admin role"
        )


def register(catalog: Catalog) -> None:
    catalog.register(STAFF)
    catalog.register(CUSTOMER)
    catalog.register(SITE)
    catalog.on_create("staff", _first_staff_must_be_admin)
