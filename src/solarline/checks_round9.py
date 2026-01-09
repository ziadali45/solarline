"""Round-nine reconciliation checks registry."""

from __future__ import annotations

from solarline.checkspec import Check, checks_from, field_checks

__all__ = ["CHECKS_ROUND9", "checks_from", "field_checks"]

CHECKS_ROUND9: tuple[Check, ...] = field_checks(
    "reviewed_thermal_hotspots_over|Reviewed thermal scans sat inside hotspot limit|"
    "thermal_scan|hotspot_limit|hotspots|reviewed,closed|>",
    "verified_cooling_airflow_low|Verified cooling checks met airflow minimum|"
    "cooling_check|minimum_airflow_bp|airflow_bp|verified,closed|<",
    "accepted_derating_over|Accepted derating reviews sat inside limit|"
    "heat_derating_review|derating_limit_bp|derating_bp|accepted,applied|>",
    "passed_junction_failures_over|Passed junction inspections failed fewer than checked|"
    "junction_box_inspection|boxes_checked|boxes_failed|passed,closed|>",
    "verified_remediation_incomplete|Verified thermal remediation completed every action|"
    "thermal_remediation|actions_required|actions_done|verified,closed|<",
)
