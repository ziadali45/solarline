"""People and places: staff seats, customers and installation sites."""

from __future__ import annotations

from solarline import declarations, errors
from solarline.engine import Catalog
from solarline.store import Row, Store

STAFF = declarations.Entity(
    name="staff",
    fields=(
        declarations.text("full_name"),
        declarations.enum(
            "role", ("admin", "operations", "engineer", "commercial", "finance", "viewer")
        ),
        declarations.text("email", unique=True),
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

CUSTOMER = declarations.Entity(
    name="customer",
    fields=(
        declarations.text("name"),
        declarations.enum("kind", ("residential", "commercial", "industrial", "utility")),
        declarations.text("email", unique=True),
        declarations.text("phone", required=False),
        declarations.cents("credit_limit_cents", minimum=0),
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

SITE = declarations.Entity(
    name="site",
    fields=(
        declarations.ref("customer_id", "customer"),
        declarations.text("address"),
        declarations.integer("latitude_microdeg", minimum=-90_000_000, maximum=90_000_000),
        declarations.integer("longitude_microdeg", minimum=-180_000_000, maximum=180_000_000),
        declarations.enum("mounting", ("roof", "ground", "carport", "facade", "floating")),
        declarations.integer("usable_area_m2", minimum=1),
        declarations.text("grid_region"),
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
    readonly_fields=("customer_id",),
    summary_fields=("address", "mounting", "grid_region"),
)


def _first_staff_must_be_admin(
    store: Store, entity: declarations.Entity, row: Row, actor: str
) -> None:
    """Bootstrap rule: the registry locks on an admin, never a viewer."""
    if store.count_rows("staff") == 0 and row["role"] != "admin":
        raise errors.RefusalError(
            "bootstrap_admin", "the first staff member must have the admin role"
        )


ENTITIES = (
    STAFF,
    CUSTOMER,
    SITE,
)


def register_hooks(catalog: Catalog) -> None:
    catalog.on_create("staff", _first_staff_must_be_admin)
