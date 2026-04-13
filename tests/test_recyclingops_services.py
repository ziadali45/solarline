"""Recycling operations workflow gates assert outcomes."""

from solarline import services_recyclingops
from solarline.engine import Engine
from tests import conftest as _conftest
from tests.conftest import assert_refusal

make_module_recycling_batch = _conftest.make_module_recycling_batch
make_glass_recovery_yield = _conftest.make_glass_recovery_yield
make_aluminium_frame_recovery = _conftest.make_aluminium_frame_recovery
make_hazardous_waste_manifest = _conftest.make_hazardous_waste_manifest
make_panel_reuse_grading = _conftest.make_panel_reuse_grading
make_recycling_contractor_audit = _conftest.make_recycling_contractor_audit
make_battery_recycling_shipment = _conftest.make_battery_recycling_shipment
make_silicon_recovery_trial = _conftest.make_silicon_recovery_trial
make_end_of_life_provision = _conftest.make_end_of_life_provision
make_decommissioning_waste_plan = _conftest.make_decommissioning_waste_plan


def test_process_module_recycling_batch_gate(seeded_engine: Engine) -> None:
    make_module_recycling_batch(seeded_engine, "r9recyclingops1bad", modules_recycled="760")
    with assert_refusal("recycled_over_received"):
        services_recyclingops.process_module_recycling_batch(
            seeded_engine, "r9recyclingops1bad", "boss"
        )
    make_module_recycling_batch(seeded_engine, "r9recyclingops1", processed_on="2027-11-01")
    done = services_recyclingops.process_module_recycling_batch(
        seeded_engine, "r9recyclingops1", "boss"
    )
    assert done["state"] == "processed"


def test_verify_glass_recovery_yield_gate(seeded_engine: Engine) -> None:
    make_glass_recovery_yield(seeded_engine, "r9recyclingops2bad", yield_bp="6900")
    with assert_refusal("glass_yield_low"):
        services_recyclingops.verify_glass_recovery_yield(
            seeded_engine, "r9recyclingops2bad", "boss"
        )
    make_glass_recovery_yield(seeded_engine, "r9recyclingops2", assayed_on="2027-11-02")
    done = services_recyclingops.verify_glass_recovery_yield(
        seeded_engine, "r9recyclingops2", "boss"
    )
    assert done["state"] == "verified"


def test_complete_aluminium_frame_recovery_gate(seeded_engine: Engine) -> None:
    make_aluminium_frame_recovery(seeded_engine, "r9recyclingops3bad", frames_recovered="720")
    with assert_refusal("frames_over_stripped"):
        services_recyclingops.complete_aluminium_frame_recovery(
            seeded_engine, "r9recyclingops3bad", "boss"
        )
    make_aluminium_frame_recovery(seeded_engine, "r9recyclingops3", stripped_on="2027-11-03")
    done = services_recyclingops.complete_aluminium_frame_recovery(
        seeded_engine, "r9recyclingops3", "boss"
    )
    assert done["state"] == "completed"


def test_verify_hazardous_waste_manifest_gate(seeded_engine: Engine) -> None:
    make_hazardous_waste_manifest(seeded_engine, "r9recyclingops4bad", drums_shipped="48")
    with assert_refusal("drums_over_manifest"):
        services_recyclingops.verify_hazardous_waste_manifest(
            seeded_engine, "r9recyclingops4bad", "boss"
        )
    make_hazardous_waste_manifest(seeded_engine, "r9recyclingops4", shipped_on="2027-11-04")
    done = services_recyclingops.verify_hazardous_waste_manifest(
        seeded_engine, "r9recyclingops4", "boss"
    )
    assert done["state"] == "verified"


def test_grade_panel_reuse_grading_gate(seeded_engine: Engine) -> None:
    make_panel_reuse_grading(seeded_engine, "r9recyclingops5bad", panels_passed="510")
    with assert_refusal("passed_panels_over_graded"):
        services_recyclingops.grade_panel_reuse_grading(seeded_engine, "r9recyclingops5bad", "boss")
    make_panel_reuse_grading(seeded_engine, "r9recyclingops5", graded_on="2027-11-05")
    done = services_recyclingops.grade_panel_reuse_grading(seeded_engine, "r9recyclingops5", "boss")
    assert done["state"] == "graded"


def test_accept_recycling_contractor_audit_gate(seeded_engine: Engine) -> None:
    make_recycling_contractor_audit(seeded_engine, "r9recyclingops6bad", diversion_bp="8200")
    with assert_refusal("diversion_below_target"):
        services_recyclingops.accept_recycling_contractor_audit(
            seeded_engine, "r9recyclingops6bad", "boss"
        )
    make_recycling_contractor_audit(seeded_engine, "r9recyclingops6", inspected_on="2027-11-06")
    done = services_recyclingops.accept_recycling_contractor_audit(
        seeded_engine, "r9recyclingops6", "boss"
    )
    assert done["state"] == "accepted"


def test_consign_battery_recycling_shipment_gate(seeded_engine: Engine) -> None:
    make_battery_recycling_shipment(seeded_engine, "r9recyclingops7bad", cells_shipped="3100")
    with assert_refusal("cells_over_stored"):
        services_recyclingops.consign_battery_recycling_shipment(
            seeded_engine, "r9recyclingops7bad", "boss"
        )
    make_battery_recycling_shipment(seeded_engine, "r9recyclingops7", consigned_on="2027-11-07")
    done = services_recyclingops.consign_battery_recycling_shipment(
        seeded_engine, "r9recyclingops7", "boss"
    )
    assert done["state"] == "consigned"


def test_review_silicon_recovery_trial_gate(seeded_engine: Engine) -> None:
    make_silicon_recovery_trial(seeded_engine, "r9recyclingops8bad", purity_bp="8800")
    with assert_refusal("silicon_purity_low"):
        services_recyclingops.review_silicon_recovery_trial(
            seeded_engine, "r9recyclingops8bad", "boss"
        )
    make_silicon_recovery_trial(seeded_engine, "r9recyclingops8", trialled_on="2027-11-08")
    done = services_recyclingops.review_silicon_recovery_trial(
        seeded_engine, "r9recyclingops8", "boss"
    )
    assert done["state"] == "reviewed"


def test_accept_end_of_life_provision_gate(seeded_engine: Engine) -> None:
    make_end_of_life_provision(seeded_engine, "r9recyclingops9bad", provision_cents="164000.00")
    with assert_refusal("eol_provision_short"):
        services_recyclingops.accept_end_of_life_provision(
            seeded_engine, "r9recyclingops9bad", "boss"
        )
    make_end_of_life_provision(seeded_engine, "r9recyclingops9", provided_on="2027-11-09")
    done = services_recyclingops.accept_end_of_life_provision(
        seeded_engine, "r9recyclingops9", "boss"
    )
    assert done["state"] == "accepted"


def test_complete_decommissioning_waste_plan_gate(seeded_engine: Engine) -> None:
    make_decommissioning_waste_plan(seeded_engine, "r9recyclingops10bad", tonnes_removed="520")
    with assert_refusal("waste_removal_short"):
        services_recyclingops.complete_decommissioning_waste_plan(
            seeded_engine, "r9recyclingops10bad", "boss"
        )
    make_decommissioning_waste_plan(seeded_engine, "r9recyclingops10", due_on="2027-11-24")
    done = services_recyclingops.complete_decommissioning_waste_plan(
        seeded_engine, "r9recyclingops10", "boss"
    )
    assert done["state"] == "completed"
