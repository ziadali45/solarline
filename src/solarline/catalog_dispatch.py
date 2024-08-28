"""Battery dispatch: schedules and executed dispatch events.

A schedule states the intended charge/discharge windows for a site
battery; each event records what actually ran, so planned versus
executed energy can be reconciled rather than assumed.
"""

from __future__ import annotations

from solarline import declarations

DISPATCH_SCHEDULE = declarations.Entity(
    name="dispatch_schedule",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.ref("battery_model_id", "battery_model"),
        declarations.day("valid_from"),
        declarations.day("valid_until"),
        declarations.enum("strategy", ("peak_shaving", "arbitrage", "reserve", "self_consumption")),
        declarations.integer("charge_window_start_minute", minimum=0, maximum=1439),
        declarations.integer("discharge_window_start_minute", minimum=0, maximum=1439),
        declarations.bp("reserve_floor_bp"),
        declarations.integer("max_cycles_per_day", minimum=1),
    ),
    states=("draft", "active", "suspended", "retired"),
    transitions={
        "draft": ("active", "retired"),
        "active": ("suspended", "retired"),
        "suspended": ("active", "retired"),
        "retired": (),
    },
    readonly_fields=("site_id", "battery_model_id"),
    summary_fields=("site_id", "strategy", "valid_until"),
)

DISPATCH_EVENT = declarations.Entity(
    name="dispatch_event",
    fields=(
        declarations.ref("schedule_id", "dispatch_schedule"),
        declarations.day("event_on"),
        declarations.enum("direction", ("charge", "discharge", "reserve_hold")),
        declarations.integer("energy_wh", minimum=0),
        declarations.integer("peak_power_w", minimum=0),
        declarations.bp("starting_soc_bp"),
        declarations.bp("ending_soc_bp"),
        declarations.cents("revenue_cents"),
        declarations.text("trigger"),
    ),
    states=("planned", "executed", "curtailed", "failed", "cancelled"),
    transitions={
        "planned": ("executed", "curtailed", "failed", "cancelled"),
        "executed": (),
        "curtailed": (),
        "failed": (),
        "cancelled": (),
    },
    readonly_fields=("schedule_id",),
    summary_fields=("schedule_id", "event_on", "direction", "energy_wh"),
)

ENTITIES = (DISPATCH_SCHEDULE, DISPATCH_EVENT)
