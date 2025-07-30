"""
Grid code compliance workflows: Frequency response, voltage dips, power quality and
harmonics proven against the connection agreement, not asserted.
"""

from __future__ import annotations

from solarline import engine, store, workflow


def accept_frequency_response(engine: engine.Engine, record_id: str, actor: str) -> store.Row:
    """Move a frequency response test to accepted when its stated terms hold."""
    return workflow.gated_transition(
        engine,
        actor,
        "engineering.manage",
        "frequency_response_test",
        record_id,
        "performed",
        "accepted",
        lambda row: (
            int(row["response_ms"]) > int(row["limit_ms"])
            or int(row["delivered_kw"]) < int(row["contracted_kw"])
        ),
        "frequency_response_short",
        "response slower than limit or delivery under contract",
    )


def accept_voltage_dip(engine: engine.Engine, record_id: str, actor: str) -> store.Row:
    """Move a voltage dip test to accepted when its stated terms hold."""
    return workflow.gated_transition(
        engine,
        actor,
        "engineering.manage",
        "voltage_dip_test",
        record_id,
        "performed",
        "accepted",
        lambda row: (
            row["outcome"] != "stayed_connected"
            or int(row["dip_duration_ms"]) < int(row["required_duration_ms"])
        ),
        "voltage_dip_failed",
        "inverter tripped or dip shorter than required",
    )


def report_power_quality(engine: engine.Engine, record_id: str, actor: str) -> store.Row:
    """Move a power quality measurement to reported when its stated terms hold."""
    return workflow.gated_transition(
        engine,
        actor,
        "engineering.manage",
        "power_quality_measurement",
        record_id,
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


def issue_harmonic_assessment(engine: engine.Engine, record_id: str, actor: str) -> store.Row:
    """Move a harmonic assessment to issued when its stated terms hold."""
    return workflow.gated_transition(
        engine,
        actor,
        "engineering.manage",
        "harmonic_assessment",
        record_id,
        "draft",
        "issued",
        lambda row: int(row["thd_bp"]) > int(row["limit_bp"]) and row["mitigation"] == "none",
        "harmonic_mitigation_missing",
        "distortion over limit with no mitigation stated",
    )
