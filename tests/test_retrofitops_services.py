"""Retrofit operations workflow gates assert outcomes."""

from solarline import services_retrofitops
from solarline.engine import Engine
from tests import conftest as _conftest
from tests.conftest import assert_refusal

make_optimizer_retrofit_batch = _conftest.make_optimizer_retrofit_batch
make_inverter_upgrade_record = _conftest.make_inverter_upgrade_record
make_bifacial_panel_retrofit = _conftest.make_bifacial_panel_retrofit
make_tracker_controller_retrofit = _conftest.make_tracker_controller_retrofit
make_monitoring_gateway_retrofit = _conftest.make_monitoring_gateway_retrofit
make_battery_storage_retrofit = _conftest.make_battery_storage_retrofit
make_dc_combiner_rewiring = _conftest.make_dc_combiner_rewiring
make_roof_rail_reinforcement = _conftest.make_roof_rail_reinforcement
make_retrofit_commissioning_test = _conftest.make_retrofit_commissioning_test
make_retrofit_yield_uplift_review = _conftest.make_retrofit_yield_uplift_review


def test_install_optimizer_retrofit_batch_gate(seeded_engine: Engine) -> None:
    make_optimizer_retrofit_batch(seeded_engine, "r9retrofitops1bad", optimizers_fitted="455")
    with assert_refusal("optimizers_fitted_short"):
        services_retrofitops.install_optimizer_retrofit_batch(
            seeded_engine, "r9retrofitops1bad", "boss"
        )
    make_optimizer_retrofit_batch(seeded_engine, "r9retrofitops1", fitted_on="2027-11-02")
    done = services_retrofitops.install_optimizer_retrofit_batch(
        seeded_engine, "r9retrofitops1", "boss"
    )
    assert done["state"] == "installed"


def test_verify_inverter_upgrade_record_gate(seeded_engine: Engine) -> None:
    make_inverter_upgrade_record(seeded_engine, "r9retrofitops2bad", upgraded_capacity_kw="1100")
    with assert_refusal("upgrade_capacity_short"):
        services_retrofitops.verify_inverter_upgrade_record(
            seeded_engine, "r9retrofitops2bad", "boss"
        )
    make_inverter_upgrade_record(seeded_engine, "r9retrofitops2", upgraded_on="2027-11-03")
    done = services_retrofitops.verify_inverter_upgrade_record(
        seeded_engine, "r9retrofitops2", "boss"
    )
    assert done["state"] == "verified"


def test_complete_bifacial_panel_retrofit_gate(seeded_engine: Engine) -> None:
    make_bifacial_panel_retrofit(seeded_engine, "r9retrofitops3bad", bifacial_panels_fitted="610")
    with assert_refusal("bifacial_panels_short"):
        services_retrofitops.complete_bifacial_panel_retrofit(
            seeded_engine, "r9retrofitops3bad", "boss"
        )
    make_bifacial_panel_retrofit(seeded_engine, "r9retrofitops3", swapped_on="2027-11-04")
    done = services_retrofitops.complete_bifacial_panel_retrofit(
        seeded_engine, "r9retrofitops3", "boss"
    )
    assert done["state"] == "completed"


def test_commission_tracker_controller_retrofit_gate(seeded_engine: Engine) -> None:
    make_tracker_controller_retrofit(seeded_engine, "r9retrofitops4bad", controllers_replaced="31")
    with assert_refusal("tracker_controllers_short"):
        services_retrofitops.commission_tracker_controller_retrofit(
            seeded_engine, "r9retrofitops4bad", "boss"
        )
    make_tracker_controller_retrofit(seeded_engine, "r9retrofitops4", replaced_on="2027-11-05")
    done = services_retrofitops.commission_tracker_controller_retrofit(
        seeded_engine, "r9retrofitops4", "boss"
    )
    assert done["state"] == "commissioned"


def test_validate_monitoring_gateway_retrofit_gate(seeded_engine: Engine) -> None:
    make_monitoring_gateway_retrofit(seeded_engine, "r9retrofitops5bad", gateways_online="12")
    with assert_refusal("gateways_offline"):
        services_retrofitops.validate_monitoring_gateway_retrofit(
            seeded_engine, "r9retrofitops5bad", "boss"
        )
    make_monitoring_gateway_retrofit(seeded_engine, "r9retrofitops5", validated_on="2027-11-06")
    done = services_retrofitops.validate_monitoring_gateway_retrofit(
        seeded_engine, "r9retrofitops5", "boss"
    )
    assert done["state"] == "validated"


def test_energise_battery_storage_retrofit_gate(seeded_engine: Engine) -> None:
    make_battery_storage_retrofit(seeded_engine, "r9retrofitops6bad", storage_kwh_added="1600")
    with assert_refusal("storage_retrofit_short"):
        services_retrofitops.energise_battery_storage_retrofit(
            seeded_engine, "r9retrofitops6bad", "boss"
        )
    make_battery_storage_retrofit(seeded_engine, "r9retrofitops6", energised_on="2027-11-07")
    done = services_retrofitops.energise_battery_storage_retrofit(
        seeded_engine, "r9retrofitops6", "boss"
    )
    assert done["state"] == "energised"


def test_rewire_dc_combiner_rewiring_gate(seeded_engine: Engine) -> None:
    make_dc_combiner_rewiring(seeded_engine, "r9retrofitops7bad", combiners_rewired="24")
    with assert_refusal("combiners_unrewired"):
        services_retrofitops.rewire_dc_combiner_rewiring(seeded_engine, "r9retrofitops7bad", "boss")
    make_dc_combiner_rewiring(seeded_engine, "r9retrofitops7", rewired_on="2027-11-08")
    done = services_retrofitops.rewire_dc_combiner_rewiring(seeded_engine, "r9retrofitops7", "boss")
    assert done["state"] == "rewired"


def test_reinforce_roof_rail_reinforcement_gate(seeded_engine: Engine) -> None:
    make_roof_rail_reinforcement(seeded_engine, "r9retrofitops8bad", rails_strengthened="285")
    with assert_refusal("rails_unstrengthened"):
        services_retrofitops.reinforce_roof_rail_reinforcement(
            seeded_engine, "r9retrofitops8bad", "boss"
        )
    make_roof_rail_reinforcement(seeded_engine, "r9retrofitops8", strengthened_on="2027-11-09")
    done = services_retrofitops.reinforce_roof_rail_reinforcement(
        seeded_engine, "r9retrofitops8", "boss"
    )
    assert done["state"] == "reinforced"


def test_pass_retrofit_commissioning_test_gate(seeded_engine: Engine) -> None:
    make_retrofit_commissioning_test(
        seeded_engine, "r9retrofitops9bad", commissioning_tests_passed="47"
    )
    with assert_refusal("commissioning_tests_short"):
        services_retrofitops.pass_retrofit_commissioning_test(
            seeded_engine, "r9retrofitops9bad", "boss"
        )
    make_retrofit_commissioning_test(seeded_engine, "r9retrofitops9", due_on="2027-11-22")
    done = services_retrofitops.pass_retrofit_commissioning_test(
        seeded_engine, "r9retrofitops9", "boss"
    )
    assert done["state"] == "passed"


def test_accept_retrofit_yield_uplift_review_gate(seeded_engine: Engine) -> None:
    make_retrofit_yield_uplift_review(seeded_engine, "r9retrofitops10bad", yield_uplift_bp="520")
    with assert_refusal("yield_uplift_short"):
        services_retrofitops.accept_retrofit_yield_uplift_review(
            seeded_engine, "r9retrofitops10bad", "boss"
        )
    make_retrofit_yield_uplift_review(seeded_engine, "r9retrofitops10", reviewed_on="2027-11-10")
    done = services_retrofitops.accept_retrofit_yield_uplift_review(
        seeded_engine, "r9retrofitops10", "boss"
    )
    assert done["state"] == "accepted"
