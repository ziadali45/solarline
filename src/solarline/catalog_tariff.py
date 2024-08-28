"""Tariff optimisation: plans, priced periods, runs and commitments.

A tariff plan is the supplier contract shape; its periods price
energy by window.  An optimisation run records what a stated
strategy would have saved against a stated baseline, and a savings
commitment is the figure the contractor stands behind, with the
measured figure recorded beside it rather than over it.
"""

from __future__ import annotations

from solarline import declarations

TARIFF_PLAN = declarations.seated(
    "commercial",
    name="tariff_plan",
    fields=(
        declarations.ref("customer_id", "customer"),
        declarations.text("supplier_name"),
        declarations.text("plan_code"),
        declarations.cents("standing_charge_cents_per_day", minimum=0),
        declarations.cents("export_price_cents_per_kwh", minimum=0),
        declarations.day("valid_from"),
        declarations.day("valid_until"),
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

TARIFF_PERIOD = declarations.seated(
    "commercial",
    name="tariff_period",
    fields=(
        declarations.ref("plan_id", "tariff_plan"),
        declarations.enum("window", ("peak", "shoulder", "offpeak", "super_offpeak")),
        declarations.integer("starts_minute", minimum=0, maximum=1439),
        declarations.integer("ends_minute", minimum=1, maximum=1440),
        declarations.cents("import_price_cents_per_kwh", minimum=0),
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

OPTIMISATION_RUN = declarations.seated(
    "engineering",
    name="optimisation_run",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.ref("plan_id", "tariff_plan"),
        declarations.enum(
            "strategy", ("load_shift", "peak_shave", "battery_arbitrage", "export_cap")
        ),
        declarations.day("period_start"),
        declarations.day("period_end"),
        declarations.integer("baseline_cost_cents", minimum=0),
        declarations.integer("optimised_cost_cents", minimum=0),
        declarations.integer("shifted_wh", minimum=0),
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

SAVINGS_COMMITMENT = declarations.seated(
    "commercial",
    name="savings_commitment",
    fields=(
        declarations.ref("run_id", "optimisation_run"),
        declarations.ref("customer_id", "customer"),
        declarations.cents("committed_saving_cents", minimum=0),
        declarations.cents("measured_saving_cents", required=False),
        declarations.bp("confidence_bp"),
        declarations.day("committed_on"),
        declarations.day("measured_on", required=False),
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
