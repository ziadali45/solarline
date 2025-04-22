"""Repowering: assessments, replacement programmes, yield uplift.

Mid-life plants earn more from new modules on old structures.
Assessments state current and projected yield, programmes state
modules replaced and downtime, and uplift records prove what the
repowering actually delivered against the promise.
"""

from __future__ import annotations

from solarline import declarations

REPOWERING_ASSESSMENT = declarations.seated(
    "engineering",
    name="repowering_assessment",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.day("assessed_on"),
        declarations.integer("current_capacity_w", minimum=0),
        declarations.integer("proposed_capacity_w", minimum=0),
        declarations.integer("current_yield_kwh", minimum=0),
        declarations.integer("projected_yield_kwh", minimum=0),
    ),
    states=("commissioned", "in_progress", "issued"),
    transitions={
        "commissioned": ("in_progress",),
        "in_progress": ("issued",),
        "issued": (),
    },
    readonly_fields=("site_id", "assessed_on"),
    summary_fields=("site_id", "current_capacity_w", "proposed_capacity_w"),
)

MODULE_REPLACEMENT_PROGRAMME = declarations.seated(
    "ops",
    name="module_replacement_programme",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.integer("modules_planned", minimum=0),
        declarations.integer("modules_replaced", minimum=0),
        declarations.day("starts_on"),
        declarations.day("finishes_on"),
        declarations.cents("budget_cents"),
    ),
    states=("planned", "in_progress", "completed", "cancelled"),
    transitions={
        "planned": ("in_progress", "cancelled"),
        "in_progress": ("completed", "cancelled"),
        "completed": (),
        "cancelled": (),
    },
    readonly_fields=("site_id", "starts_on"),
    summary_fields=("site_id", "modules_planned", "modules_replaced", "finishes_on"),
)

INVERTER_UPGRADE = declarations.seated(
    "engineering",
    name="inverter_upgrade",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.text("old_model"),
        declarations.text("new_model"),
        declarations.integer("old_capacity_w", minimum=0),
        declarations.integer("new_capacity_w", minimum=0),
        declarations.day("upgraded_on"),
    ),
    states=("planned", "installed", "commissioned"),
    transitions={
        "planned": ("installed",),
        "installed": ("commissioned",),
        "commissioned": (),
    },
    readonly_fields=("site_id", "old_model", "new_model"),
    summary_fields=("site_id", "old_model", "new_model", "new_capacity_w"),
)

YIELD_UPLIFT_RECORD = declarations.seated(
    "engineering",
    name="yield_uplift_record",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.day("measured_from"),
        declarations.day("measured_until"),
        declarations.integer("baseline_kwh", minimum=0),
        declarations.integer("actual_kwh", minimum=0),
    ),
    states=("measuring", "reported", "verified"),
    transitions={
        "measuring": ("reported",),
        "reported": ("verified",),
        "verified": (),
    },
    readonly_fields=("site_id", "measured_from"),
    summary_fields=("site_id", "measured_from", "baseline_kwh", "actual_kwh"),
)

ENTITIES = (
    REPOWERING_ASSESSMENT,
    MODULE_REPLACEMENT_PROGRAMME,
    INVERTER_UPGRADE,
    YIELD_UPLIFT_RECORD,
)
