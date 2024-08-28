"""Asset registry depth: components, transfers, retirements, values.

An installed asset is made of components with their own lives and
replacement costs.  Transfers move an asset between sites with the
reason stated, retirements close its life with residual and
disposal figures, and valuations record book against market value
on a stated date by a named valuer.
"""

from __future__ import annotations

from solarline import declarations

ASSET_COMPONENT = declarations.seated(
    "ops",
    name="asset_component",
    fields=(
        declarations.ref("asset_id", "installed_asset"),
        declarations.enum("kind", ("module", "inverter_board", "fan", "sensor", "cable", "mount")),
        declarations.text("serial_number", required=False),
        declarations.day("installed_on"),
        declarations.integer("expected_life_days", minimum=1),
        declarations.cents("replacement_cost_cents", minimum=0),
    ),
    states=("in_service", "degraded", "failed", "replaced", "removed"),
    transitions={
        "in_service": ("degraded", "failed", "removed"),
        "degraded": ("failed", "replaced", "removed"),
        "failed": ("replaced", "removed"),
        "replaced": (),
        "removed": (),
    },
    readonly_fields=("asset_id", "installed_on"),
    summary_fields=("asset_id", "kind", "expected_life_days"),
)

ASSET_TRANSFER = declarations.seated(
    "ops",
    name="asset_transfer",
    fields=(
        declarations.ref("asset_id", "installed_asset"),
        declarations.ref("from_site_id", "site"),
        declarations.ref("to_site_id", "site"),
        declarations.day("moved_on"),
        declarations.enum("reason", ("redeploy", "repair", "upgrade", "decommission")),
        declarations.cents("transport_cost_cents", minimum=0),
    ),
    states=("planned", "in_transit", "completed", "cancelled"),
    transitions={
        "planned": ("in_transit", "cancelled"),
        "in_transit": ("completed", "cancelled"),
        "completed": (),
        "cancelled": (),
    },
    readonly_fields=("asset_id", "from_site_id", "to_site_id"),
    summary_fields=("asset_id", "from_site_id", "to_site_id", "moved_on"),
)

ASSET_RETIREMENT = declarations.seated(
    "ops",
    name="asset_retirement",
    fields=(
        declarations.ref("asset_id", "installed_asset"),
        declarations.day("retired_on"),
        declarations.enum("method", ("recycled", "resold", "scrapped", "returned")),
        declarations.cents("residual_value_cents", minimum=0),
        declarations.cents("disposal_cost_cents", minimum=0),
        declarations.text("certificate_reference", required=False),
    ),
    states=("proposed", "approved", "completed", "rejected"),
    transitions={
        "proposed": ("approved", "rejected"),
        "approved": ("completed",),
        "completed": (),
        "rejected": (),
    },
    readonly_fields=("asset_id",),
    summary_fields=("asset_id", "method", "retired_on", "residual_value_cents"),
)

ASSET_VALUATION = declarations.seated(
    "finance",
    name="asset_valuation",
    fields=(
        declarations.ref("asset_id", "installed_asset"),
        declarations.ref("valuer_id", "staff"),
        declarations.day("valued_on"),
        declarations.cents("book_value_cents", minimum=0),
        declarations.cents("market_value_cents", minimum=0),
        declarations.enum("basis", ("cost", "market", "insurance", "impairment")),
    ),
    states=("draft", "issued", "superseded"),
    transitions={
        "draft": ("issued",),
        "issued": ("superseded",),
        "superseded": (),
    },
    readonly_fields=("asset_id", "valued_on"),
    summary_fields=("asset_id", "valued_on", "book_value_cents", "market_value_cents"),
)

ENTITIES = (ASSET_COMPONENT, ASSET_TRANSFER, ASSET_RETIREMENT, ASSET_VALUATION)
