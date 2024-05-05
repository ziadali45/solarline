"""Tariff optimisation: plans, priced periods, runs and commitments.

A tariff plan is the supplier contract shape; its periods price
energy by window.  An optimisation run records what a stated
strategy would have saved against a stated baseline, and a savings
commitment is the figure the contractor stands behind, with the
measured figure recorded beside it rather than over it.
"""

from __future__ import annotations

from solarline.declarations import bp, cents, day, enum, integer, ref, seated, text

TARIFF_PLAN = seated(
    "commercial",
    name="tariff_plan",
    fields=(
        ref("customer_id", "customer"),
        text("supplier_name"),
        text("plan_code"),
        cents("standing_charge_cents_per_day", minimum=0),
        cents("export_price_cents_per_kwh", minimum=0),
        day("valid_from"),
        day("valid_until"),
    ),
    states=("draft", "active", "superseded", "expired"),
    transitions={
        "draft": ("active", "expired"),
        "active": ("superseded", "expired"),
        "superseded": (),
        "expired": (),
    },
    readonly_fields=("customer_id", "valid_from"),
    summary_fields=("customer_id", "supplier_name", "plan_code", "valid_until"),
)

TARIFF_PERIOD = seated(
    "commercial",
    name="tariff_period",
    fields=(
        ref("plan_id", "tariff_plan"),
        enum("window", ("peak", "shoulder", "offpeak", "super_offpeak")),
        integer("starts_minute", minimum=0, maximum=1439),
        integer("ends_minute", minimum=1, maximum=1440),
        cents("import_price_cents_per_kwh", minimum=0),
    ),
    states=("draft", "active", "superseded"),
    transitions={
        "draft": ("active",),
        "active": ("superseded",),
        "superseded": (),
    },
    readonly_fields=("plan_id", "window"),
    summary_fields=("plan_id", "window", "import_price_cents_per_kwh"),
)

OPTIMISATION_RUN = seated(
    "engineering",
    name="optimisation_run",
    fields=(
        ref("site_id", "site"),
        ref("plan_id", "tariff_plan"),
        enum("strategy", ("load_shift", "peak_shave", "battery_arbitrage", "export_cap")),
        day("period_start"),
        day("period_end"),
        integer("baseline_cost_cents", minimum=0),
        integer("optimised_cost_cents", minimum=0),
        integer("shifted_wh", minimum=0),
    ),
    states=("draft", "issued", "accepted", "rejected", "superseded"),
    transitions={
        "draft": ("issued",),
        "issued": ("accepted", "rejected", "superseded"),
        "accepted": ("superseded",),
        "rejected": (),
        "superseded": (),
    },
    readonly_fields=("site_id", "plan_id", "period_start", "period_end"),
    summary_fields=("site_id", "strategy", "baseline_cost_cents", "optimised_cost_cents"),
)

SAVINGS_COMMITMENT = seated(
    "commercial",
    name="savings_commitment",
    fields=(
        ref("run_id", "optimisation_run"),
        ref("customer_id", "customer"),
        cents("committed_saving_cents", minimum=0),
        cents("measured_saving_cents", required=False),
        bp("confidence_bp"),
        day("committed_on"),
        day("measured_on", required=False),
    ),
    states=("committed", "measured", "met", "missed", "withdrawn"),
    transitions={
        "committed": ("measured", "withdrawn"),
        "measured": ("met", "missed"),
        "met": (),
        "missed": (),
        "withdrawn": (),
    },
    readonly_fields=("run_id", "customer_id", "committed_saving_cents"),
    summary_fields=("customer_id", "committed_saving_cents", "confidence_bp"),
)

ENTITIES = (TARIFF_PLAN, TARIFF_PERIOD, OPTIMISATION_RUN, SAVINGS_COMMITMENT)
