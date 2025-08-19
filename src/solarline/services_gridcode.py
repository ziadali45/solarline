"""
Grid code compliance workflows: Frequency response, voltage dips, power quality and
harmonics proven against the connection agreement, not asserted.
"""

from __future__ import annotations

from solarline import workflow

accept_frequency_response = workflow.gate(
    "engineering.manage",
    "frequency_response_test",
    "performed",
    "accepted",
    lambda row: (
        int(row["response_ms"]) > int(row["limit_ms"])
        or int(row["delivered_kw"]) < int(row["contracted_kw"])
    ),
    "frequency_response_short",
    "response slower than limit or delivery under contract",
)

accept_voltage_dip = workflow.gate(
    "engineering.manage",
    "voltage_dip_test",
    "performed",
    "accepted",
    lambda row: (
        row["outcome"] != "stayed_connected"
        or int(row["dip_duration_ms"]) < int(row["required_duration_ms"])
    ),
    "voltage_dip_failed",
    "inverter tripped or dip shorter than required",
)

report_power_quality = workflow.gate(
    "engineering.manage",
    "power_quality_measurement",
    "analysed",
    "reported",
    lambda row: (
        row["verdict"] == "pass"
        and (
            int(row["voltage_deviation_bp"]) > 500
            or int(row["flicker_x100"]) > 100
            or int(row["unbalance_bp"]) > 200
        )
    ),
    "power_quality_verdict_mismatch",
    "pass verdict outside stated power quality bands",
)

issue_harmonic_assessment = workflow.gate(
    "engineering.manage",
    "harmonic_assessment",
    "draft",
    "issued",
    lambda row: int(row["thd_bp"]) > int(row["limit_bp"]) and row["mitigation"] == "none",
    "harmonic_mitigation_missing",
    "distortion over limit with no mitigation stated",
)
