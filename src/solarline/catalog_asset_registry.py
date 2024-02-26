"""Asset registry depth: components, transfers, retirements, values.

An installed asset is made of components with their own lives and
replacement costs.  Transfers move an asset between sites with the
reason stated, retirements close its life with residual and
disposal figures, and valuations record book against market value
on a stated date by a named valuer.
"""

from __future__ import annotations

from solarline.declarations import cents, day, enum, integer, ref, seated, text

ASSET_COMPONENT = seated(
    "ops",
    name="asset_component",
    fields=(
        ref("asset_id", "installed_asset"),
        enum("kind", ("module", "inverter_board", "fan", "sensor", "cable", "mount")),
        text("serial_number", required=False),
        day("installed_on"),
        integer("expected_life_days", minimum=1),
        cents("replacement_cost_cents", minimum=0),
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

ASSET_TRANSFER = seated(
    "ops",
    name="asset_transfer",
    fields=(
        ref("asset_id", "installed_asset"),
        ref("from_site_id", "site"),
        ref("to_site_id", "site"),
        day("moved_on"),
        enum("reason", ("redeploy", "repair", "upgrade", "decommission")),
        cents("transport_cost_cents", minimum=0),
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

ASSET_RETIREMENT = seated(
    "ops",
    name="asset_retirement",
    fields=(
        ref("asset_id", "installed_asset"),
        day("retired_on"),
        enum("method", ("recycled", "resold", "scrapped", "returned")),
        cents("residual_value_cents", minimum=0),
        cents("disposal_cost_cents", minimum=0),
        text("certificate_reference", required=False),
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

ASSET_VALUATION = seated(
    "finance",
    name="asset_valuation",
    fields=(
        ref("asset_id", "installed_asset"),
        ref("valuer_id", "staff"),
        day("valued_on"),
        cents("book_value_cents", minimum=0),
        cents("market_value_cents", minimum=0),
        enum("basis", ("cost", "market", "insurance", "impairment")),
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
