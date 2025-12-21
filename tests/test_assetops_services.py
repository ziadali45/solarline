"""Asset operations workflow gates assert outcomes."""

from solarline import services_assetops
from solarline.engine import Engine
from tests.conftest import (
    assert_refusal,
    make_insurance_valuation,
    make_spares_audit,
    make_tool_calibration,
    make_vehicle_replacement,
)


def test_agree_insurance_valuation_gate(seeded_engine: Engine) -> None:
    make_insurance_valuation(seeded_engine, "r8assetops1bad", insured_cents="3800000.00")
    with assert_refusal("under_insured"):
        services_assetops.agree_insurance_valuation(seeded_engine, "r8assetops1bad", "boss")
    make_insurance_valuation(seeded_engine, "r8assetops1", valued_on="2027-08-15")
    done = services_assetops.agree_insurance_valuation(seeded_engine, "r8assetops1", "boss")
    assert done["state"] == "agreed"


def test_close_spares_audit_gate(seeded_engine: Engine) -> None:
    make_spares_audit(seeded_engine, "r8assetops2bad", lines_counted="180")
    seeded_engine.transition("spares_audit", "r8assetops2bad", "counted", "boss")
    with assert_refusal("spares_count_short"):
        services_assetops.close_spares_audit(seeded_engine, "r8assetops2bad", "boss")
    make_spares_audit(seeded_engine, "r8assetops2", audited_on="2027-08-15")
    seeded_engine.transition("spares_audit", "r8assetops2", "counted", "boss")
    done = services_assetops.close_spares_audit(seeded_engine, "r8assetops2", "boss")
    assert done["state"] == "closed"


def test_complete_tool_calibration_gate(seeded_engine: Engine) -> None:
    make_tool_calibration(seeded_engine, "r8assetops3bad", error_bp="520")
    with assert_refusal("tool_error_over_limit"):
        services_assetops.complete_tool_calibration(seeded_engine, "r8assetops3bad", "boss")
    make_tool_calibration(seeded_engine, "r8assetops3", tool_ref="TQ-44-2")
    done = services_assetops.complete_tool_calibration(seeded_engine, "r8assetops3", "boss")
    assert done["state"] == "calibrated"


def test_approve_vehicle_replacement_gate(seeded_engine: Engine) -> None:
    make_vehicle_replacement(seeded_engine, "r8assetops4bad", mileage_km="120000")
    with assert_refusal("replacement_too_early"):
        services_assetops.approve_vehicle_replacement(seeded_engine, "r8assetops4bad", "boss")
    make_vehicle_replacement(seeded_engine, "r8assetops4", vehicle_ref="VAN-7-2")
    done = services_assetops.approve_vehicle_replacement(seeded_engine, "r8assetops4", "boss")
    assert done["state"] == "approved"
