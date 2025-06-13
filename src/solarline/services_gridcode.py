"""
Grid code compliance workflows: Frequency response, voltage dips, power quality and
harmonics proven against the connection agreement, not asserted.
"""

from __future__ import annotations

from solarline import engine, errors, store, workflow


def accept_frequency_response(engine: engine.Engine, record_id: str, actor: str) -> store.Row:
    """Move a frequency response test to accepted when its stated terms hold."""
    with workflow.guarded(engine, actor, "engineering.manage") as actor:
        row = workflow.fetch_in_state(
            engine,
            "frequency_response_test",
            record_id,
            "performed",
            "frequency_response_test_not_performed",
        )
        if int(row["response_ms"]) > int(row["limit_ms"]) or int(row["delivered_kw"]) < int(
            row["contracted_kw"]
        ):
            raise errors.RefusalError(
                "frequency_response_short", "response slower than limit or delivery under contract"
            )
        return engine.transition("frequency_response_test", record_id, "accepted", actor)


def accept_voltage_dip(engine: engine.Engine, record_id: str, actor: str) -> store.Row:
    """Move a voltage dip test to accepted when its stated terms hold."""
    with workflow.guarded(engine, actor, "engineering.manage") as actor:
        row = workflow.fetch_in_state(
            engine, "voltage_dip_test", record_id, "performed", "voltage_dip_test_not_performed"
        )
        if row["outcome"] != "stayed_connected" or int(row["dip_duration_ms"]) < int(
            row["required_duration_ms"]
        ):
            raise errors.RefusalError(
                "voltage_dip_failed", "inverter tripped or dip shorter than required"
            )
        return engine.transition("voltage_dip_test", record_id, "accepted", actor)


def report_power_quality(engine: engine.Engine, record_id: str, actor: str) -> store.Row:
    """Move a power quality measurement to reported when its stated terms hold."""
    with workflow.guarded(engine, actor, "engineering.manage") as actor:
        row = workflow.fetch_in_state(
            engine,
            "power_quality_measurement",
            record_id,
            "analysed",
            "power_quality_measurement_not_analysed",
        )
        if row["verdict"] == "pass" and (
            int(row["voltage_deviation_bp"]) > 500
            or int(row["flicker_x100"]) > 100
            or int(row["unbalance_bp"]) > 200
        ):
            raise errors.RefusalError(
                "power_quality_verdict_mismatch", "pass verdict outside stated power quality bands"
            )
        return engine.transition("power_quality_measurement", record_id, "reported", actor)


def issue_harmonic_assessment(engine: engine.Engine, record_id: str, actor: str) -> store.Row:
    """Move a harmonic assessment to issued when its stated terms hold."""
    with workflow.guarded(engine, actor, "engineering.manage") as actor:
        row = workflow.fetch_in_state(
            engine, "harmonic_assessment", record_id, "draft", "harmonic_assessment_not_draft"
        )
        if int(row["thd_bp"]) > int(row["limit_bp"]) and row["mitigation"] == "none":
            raise errors.RefusalError(
                "harmonic_mitigation_missing", "distortion over limit with no mitigation stated"
            )
        return engine.transition("harmonic_assessment", record_id, "issued", actor)
