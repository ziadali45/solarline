"""Reserve operations workflow gates assert outcomes."""

from solarline import services_reserveops
from solarline.engine import Engine
from tests import conftest as _conftest
from tests.conftest import assert_refusal

make_spare_module_reserve = _conftest.make_spare_module_reserve
make_inverter_spare_stock = _conftest.make_inverter_spare_stock
make_battery_reserve_hold = _conftest.make_battery_reserve_hold
make_contingency_reserve_fund = _conftest.make_contingency_reserve_fund
make_reserve_capacity_bid = _conftest.make_reserve_capacity_bid
make_genset_fuel_reserve = _conftest.make_genset_fuel_reserve
make_cleaning_water_reserve = _conftest.make_cleaning_water_reserve
make_crew_reserve_roster = _conftest.make_crew_reserve_roster
make_reserve_replacement_schedule = _conftest.make_reserve_replacement_schedule
make_insurance_reserve_estimate = _conftest.make_insurance_reserve_estimate


def test_verify_spare_module_reserve_gate(seeded_engine: Engine) -> None:
    make_spare_module_reserve(seeded_engine, "r9reserveops1bad", modules_held="210")
    with assert_refusal("spare_modules_short"):
        services_reserveops.verify_spare_module_reserve(seeded_engine, "r9reserveops1bad", "boss")
    make_spare_module_reserve(seeded_engine, "r9reserveops1", counted_on="2027-11-01")
    done = services_reserveops.verify_spare_module_reserve(seeded_engine, "r9reserveops1", "boss")
    assert done["state"] == "verified"


def test_verify_inverter_spare_stock_gate(seeded_engine: Engine) -> None:
    make_inverter_spare_stock(seeded_engine, "r9reserveops2bad", units_held="8")
    with assert_refusal("inverter_spares_short"):
        services_reserveops.verify_inverter_spare_stock(seeded_engine, "r9reserveops2bad", "boss")
    make_inverter_spare_stock(seeded_engine, "r9reserveops2", stocked_on="2027-11-02")
    done = services_reserveops.verify_inverter_spare_stock(seeded_engine, "r9reserveops2", "boss")
    assert done["state"] == "verified"


def test_hold_battery_reserve_hold_gate(seeded_engine: Engine) -> None:
    make_battery_reserve_hold(seeded_engine, "r9reserveops3bad", charge_bp="4500")
    with assert_refusal("battery_charge_below_floor"):
        services_reserveops.hold_battery_reserve_hold(seeded_engine, "r9reserveops3bad", "boss")
    make_battery_reserve_hold(seeded_engine, "r9reserveops3", held_on="2027-11-03")
    done = services_reserveops.hold_battery_reserve_hold(seeded_engine, "r9reserveops3", "boss")
    assert done["state"] == "held"


def test_accept_contingency_reserve_fund_gate(seeded_engine: Engine) -> None:
    make_contingency_reserve_fund(seeded_engine, "r9reserveops4bad", fund_cents="90000.00")
    with assert_refusal("contingency_fund_short"):
        services_reserveops.accept_contingency_reserve_fund(
            seeded_engine, "r9reserveops4bad", "boss"
        )
    make_contingency_reserve_fund(seeded_engine, "r9reserveops4", funded_on="2027-11-04")
    done = services_reserveops.accept_contingency_reserve_fund(
        seeded_engine, "r9reserveops4", "boss"
    )
    assert done["state"] == "accepted"


def test_submit_reserve_capacity_bid_gate(seeded_engine: Engine) -> None:
    make_reserve_capacity_bid(seeded_engine, "r9reserveops5bad", bid_kw="2600")
    with assert_refusal("reserve_bid_over_qualified"):
        services_reserveops.submit_reserve_capacity_bid(seeded_engine, "r9reserveops5bad", "boss")
    make_reserve_capacity_bid(seeded_engine, "r9reserveops5", bid_on="2027-11-05")
    done = services_reserveops.submit_reserve_capacity_bid(seeded_engine, "r9reserveops5", "boss")
    assert done["state"] == "submitted"


def test_verify_genset_fuel_reserve_gate(seeded_engine: Engine) -> None:
    make_genset_fuel_reserve(seeded_engine, "r9reserveops6bad", litres_held="2400")
    with assert_refusal("fuel_reserve_short"):
        services_reserveops.verify_genset_fuel_reserve(seeded_engine, "r9reserveops6bad", "boss")
    make_genset_fuel_reserve(seeded_engine, "r9reserveops6", gauged_on="2027-11-06")
    done = services_reserveops.verify_genset_fuel_reserve(seeded_engine, "r9reserveops6", "boss")
    assert done["state"] == "verified"


def test_verify_cleaning_water_reserve_gate(seeded_engine: Engine) -> None:
    make_cleaning_water_reserve(seeded_engine, "r9reserveops7bad", tank_litres="15000")
    with assert_refusal("water_reserve_short"):
        services_reserveops.verify_cleaning_water_reserve(seeded_engine, "r9reserveops7bad", "boss")
    make_cleaning_water_reserve(seeded_engine, "r9reserveops7", measured_on="2027-11-07")
    done = services_reserveops.verify_cleaning_water_reserve(seeded_engine, "r9reserveops7", "boss")
    assert done["state"] == "verified"


def test_confirm_crew_reserve_roster_gate(seeded_engine: Engine) -> None:
    make_crew_reserve_roster(seeded_engine, "r9reserveops8bad", technicians_on_call="5")
    with assert_refusal("crew_reserve_short"):
        services_reserveops.confirm_crew_reserve_roster(seeded_engine, "r9reserveops8bad", "boss")
    make_crew_reserve_roster(seeded_engine, "r9reserveops8", rostered_on="2027-11-08")
    done = services_reserveops.confirm_crew_reserve_roster(seeded_engine, "r9reserveops8", "boss")
    assert done["state"] == "confirmed"


def test_complete_reserve_replacement_schedule_gate(seeded_engine: Engine) -> None:
    make_reserve_replacement_schedule(seeded_engine, "r9reserveops9bad", units_scheduled="15")
    with assert_refusal("reserve_replacement_short"):
        services_reserveops.complete_reserve_replacement_schedule(
            seeded_engine, "r9reserveops9bad", "boss"
        )
    make_reserve_replacement_schedule(seeded_engine, "r9reserveops9", due_on="2027-11-21")
    done = services_reserveops.complete_reserve_replacement_schedule(
        seeded_engine, "r9reserveops9", "boss"
    )
    assert done["state"] == "completed"


def test_accept_insurance_reserve_estimate_gate(seeded_engine: Engine) -> None:
    make_insurance_reserve_estimate(seeded_engine, "r9reserveops10bad", reserve_cents="62000.00")
    with assert_refusal("insurance_reserve_short"):
        services_reserveops.accept_insurance_reserve_estimate(
            seeded_engine, "r9reserveops10bad", "boss"
        )
    make_insurance_reserve_estimate(seeded_engine, "r9reserveops10", estimated_on="2027-11-09")
    done = services_reserveops.accept_insurance_reserve_estimate(
        seeded_engine, "r9reserveops10", "boss"
    )
    assert done["state"] == "accepted"
