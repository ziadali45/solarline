"""Round-ten reconciliation checks registry."""

from __future__ import annotations

from solarline.checkspec import Check, checks_from, field_checks

__all__ = ["CHECKS_ROUND10", "checks_from", "field_checks"]

CHECKS_ROUND10: tuple[Check, ...] = field_checks(
    "accepted_snow_load_over|Accepted snow loads sat inside limit|"
    "snow_load_review_record|load_limit_kg_m2|load_kg_m2|accepted,filed|>",
    "completed_snow_clearing_short|Completed clearing rounds covered planned rows|"
    "snow_clearing_round|rows_planned|rows_cleared|completed,closed|<",
    "passed_ice_dams_over|Passed ice dam inspections sat inside allowance|"
    "ice_dam_inspection|dams_allowed|dams_found|passed,closed|>",
    "verified_meltwater_blocked|Verified meltwater checks cleared every channel|"
    "meltwater_drainage_check|channels_total|channels_clear|verified,closed|<",
    "accepted_winter_yield_low|Accepted winter yields met the floor|winter_yield_review|"
    "yield_floor_bp|yield_bp|accepted,filed|<",
)
