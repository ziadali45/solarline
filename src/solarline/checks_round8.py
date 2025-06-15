"""Round-eight reconciliation checks registry."""

from __future__ import annotations

from solarline.checkspec import Check, checks_from

CHECKS_ROUND8: tuple[Check, ...] = checks_from(
    (
        "accepted_frequency_response_slow",
        "Accepted frequency tests responded inside the limit",
        "SELECT id AS record_id, limit_ms AS expected, response_ms AS actual "
        "FROM frequency_response_test WHERE state = 'accepted' AND "
        "(response_ms > limit_ms OR delivered_kw < contracted_kw)",
    ),
    (
        "accepted_voltage_dip_tripped",
        "Accepted voltage dip tests stayed connected",
        "SELECT id AS record_id, 'stayed_connected' AS expected, outcome AS "
        "actual FROM voltage_dip_test WHERE state = 'accepted' AND outcome != "
        "'stayed_connected'",
    ),
    (
        "reported_power_quality_pass_outside_bands",
        "Reported power quality passes sit inside bands",
        "SELECT id AS record_id, 500 AS expected, voltage_deviation_bp AS "
        "actual FROM power_quality_measurement WHERE state = 'reported' AND "
        "verdict = 'pass' AND (voltage_deviation_bp > 500 OR flicker_x100 > "
        "100 OR unbalance_bp > 200)",
    ),
    (
        "issued_harmonics_over_limit_unmitigated",
        "Issued harmonic assessments over limit state mitigation",
        "SELECT id AS record_id, limit_bp AS expected, thd_bp AS actual FROM "
        "harmonic_assessment WHERE state = 'issued' AND thd_bp > limit_bp AND "
        "mitigation = 'none'",
    ),
)
