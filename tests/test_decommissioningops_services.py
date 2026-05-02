"""Decommissioning operations workflow gates assert outcomes."""

from solarline import services_decommissioningops
from solarline.engine import Engine
from tests import conftest as _conftest
from tests.conftest import assert_refusal

make_array_disconnection_record = _conftest.make_array_disconnection_record
make_module_dismantling_batch = _conftest.make_module_dismantling_batch
make_inverter_decommissioning_record = _conftest.make_inverter_decommissioning_record
make_mounting_post_extraction = _conftest.make_mounting_post_extraction
make_buried_cable_recovery = _conftest.make_buried_cable_recovery
make_land_restoration_survey = _conftest.make_land_restoration_survey
make_site_handover_inspection = _conftest.make_site_handover_inspection
make_decommissioning_bond_release = _conftest.make_decommissioning_bond_release
make_asbestos_sheet_clearance = _conftest.make_asbestos_sheet_clearance
make_grid_disconnection_certificate = _conftest.make_grid_disconnection_certificate


def test_confirm_array_disconnection_record_gate(seeded_engine: Engine) -> None:
    make_array_disconnection_record(
        seeded_engine, "r9decommissioningops1bad", strings_isolated="61"
    )
    with assert_refusal("strings_left_connected"):
        services_decommissioningops.confirm_array_disconnection_record(
            seeded_engine, "r9decommissioningops1bad", "boss"
        )
    make_array_disconnection_record(
        seeded_engine, "r9decommissioningops1", isolated_on="2027-11-02"
    )
    done = services_decommissioningops.confirm_array_disconnection_record(
        seeded_engine, "r9decommissioningops1", "boss"
    )
    assert done["state"] == "confirmed"


def test_complete_module_dismantling_batch_gate(seeded_engine: Engine) -> None:
    make_module_dismantling_batch(
        seeded_engine, "r9decommissioningops2bad", modules_dismantled="1120"
    )
    with assert_refusal("dismantling_batch_short"):
        services_decommissioningops.complete_module_dismantling_batch(
            seeded_engine, "r9decommissioningops2bad", "boss"
        )
    make_module_dismantling_batch(
        seeded_engine, "r9decommissioningops2", dismantled_on="2027-11-03"
    )
    done = services_decommissioningops.complete_module_dismantling_batch(
        seeded_engine, "r9decommissioningops2", "boss"
    )
    assert done["state"] == "completed"


def test_verify_inverter_decommissioning_record_gate(seeded_engine: Engine) -> None:
    make_inverter_decommissioning_record(
        seeded_engine, "r9decommissioningops3bad", inverters_deenergised="17"
    )
    with assert_refusal("inverters_still_energised"):
        services_decommissioningops.verify_inverter_decommissioning_record(
            seeded_engine, "r9decommissioningops3bad", "boss"
        )
    make_inverter_decommissioning_record(
        seeded_engine, "r9decommissioningops3", deenergised_on="2027-11-04"
    )
    done = services_decommissioningops.verify_inverter_decommissioning_record(
        seeded_engine, "r9decommissioningops3", "boss"
    )
    assert done["state"] == "verified"


def test_extract_mounting_post_extraction_gate(seeded_engine: Engine) -> None:
    make_mounting_post_extraction(seeded_engine, "r9decommissioningops4bad", posts_extracted="790")
    with assert_refusal("posts_left_in_ground"):
        services_decommissioningops.extract_mounting_post_extraction(
            seeded_engine, "r9decommissioningops4bad", "boss"
        )
    make_mounting_post_extraction(seeded_engine, "r9decommissioningops4", extracted_on="2027-11-05")
    done = services_decommissioningops.extract_mounting_post_extraction(
        seeded_engine, "r9decommissioningops4", "boss"
    )
    assert done["state"] == "extracted"


def test_recover_buried_cable_recovery_gate(seeded_engine: Engine) -> None:
    make_buried_cable_recovery(
        seeded_engine, "r9decommissioningops5bad", cable_metres_recovered="5600"
    )
    with assert_refusal("buried_cable_left"):
        services_decommissioningops.recover_buried_cable_recovery(
            seeded_engine, "r9decommissioningops5bad", "boss"
        )
    make_buried_cable_recovery(seeded_engine, "r9decommissioningops5", recovered_on="2027-11-06")
    done = services_decommissioningops.recover_buried_cable_recovery(
        seeded_engine, "r9decommissioningops5", "boss"
    )
    assert done["state"] == "recovered"


def test_accept_land_restoration_survey_gate(seeded_engine: Engine) -> None:
    make_land_restoration_survey(seeded_engine, "r9decommissioningops6bad", topsoil_cover_bp="6100")
    with assert_refusal("topsoil_cover_short"):
        services_decommissioningops.accept_land_restoration_survey(
            seeded_engine, "r9decommissioningops6bad", "boss"
        )
    make_land_restoration_survey(seeded_engine, "r9decommissioningops6", surveyed_on="2027-11-07")
    done = services_decommissioningops.accept_land_restoration_survey(
        seeded_engine, "r9decommissioningops6", "boss"
    )
    assert done["state"] == "accepted"


def test_close_site_handover_inspection_gate(seeded_engine: Engine) -> None:
    make_site_handover_inspection(seeded_engine, "r9decommissioningops7bad", defects_closed="22")
    with assert_refusal("handover_defects_open"):
        services_decommissioningops.close_site_handover_inspection(
            seeded_engine, "r9decommissioningops7bad", "boss"
        )
    make_site_handover_inspection(seeded_engine, "r9decommissioningops7", due_on="2027-11-21")
    done = services_decommissioningops.close_site_handover_inspection(
        seeded_engine, "r9decommissioningops7", "boss"
    )
    assert done["state"] == "closed"


def test_release_decommissioning_bond_release_gate(seeded_engine: Engine) -> None:
    make_decommissioning_bond_release(
        seeded_engine, "r9decommissioningops8bad", bond_released_cents="62000.00"
    )
    with assert_refusal("bond_release_over_held"):
        services_decommissioningops.release_decommissioning_bond_release(
            seeded_engine, "r9decommissioningops8bad", "boss"
        )
    make_decommissioning_bond_release(
        seeded_engine, "r9decommissioningops8", released_on="2027-11-08"
    )
    done = services_decommissioningops.release_decommissioning_bond_release(
        seeded_engine, "r9decommissioningops8", "boss"
    )
    assert done["state"] == "released"


def test_certify_asbestos_sheet_clearance_gate(seeded_engine: Engine) -> None:
    make_asbestos_sheet_clearance(seeded_engine, "r9decommissioningops9bad", sheets_removed="96")
    with assert_refusal("asbestos_sheets_remaining"):
        services_decommissioningops.certify_asbestos_sheet_clearance(
            seeded_engine, "r9decommissioningops9bad", "boss"
        )
    make_asbestos_sheet_clearance(seeded_engine, "r9decommissioningops9", cleared_on="2027-11-09")
    done = services_decommissioningops.certify_asbestos_sheet_clearance(
        seeded_engine, "r9decommissioningops9", "boss"
    )
    assert done["state"] == "certified"


def test_approve_grid_disconnection_certificate_gate(seeded_engine: Engine) -> None:
    make_grid_disconnection_certificate(
        seeded_engine, "r9decommissioningops10bad", feeders_disconnected="4"
    )
    with assert_refusal("feeders_still_supplied"):
        services_decommissioningops.approve_grid_disconnection_certificate(
            seeded_engine, "r9decommissioningops10bad", "boss"
        )
    make_grid_disconnection_certificate(
        seeded_engine, "r9decommissioningops10", certified_on="2027-11-10"
    )
    done = services_decommissioningops.approve_grid_disconnection_certificate(
        seeded_engine, "r9decommissioningops10", "boss"
    )
    assert done["state"] == "approved"
