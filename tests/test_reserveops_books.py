"""Reserve operations book, checks and CLI assert outcomes."""

from solarline import reports, services_reserveops
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    RunCli,
    assert_book_cli,
    assert_checks_clean,
    assert_duplicate,
    failing_checks,
    make_battery_reserve_hold,
    make_cleaning_water_reserve,
    make_contingency_reserve_fund,
    make_crew_reserve_roster,
    make_genset_fuel_reserve,
    make_insurance_reserve_estimate,
    make_inverter_spare_stock,
    make_reserve_capacity_bid,
    make_reserve_replacement_schedule,
    make_spare_module_reserve,
)


def _seed_reserveops(engine: Engine) -> None:
    make_spare_module_reserve(engine, "r9reserveops1")
    services_reserveops.verify_spare_module_reserve(engine, "r9reserveops1", "boss")
    make_inverter_spare_stock(engine, "r9reserveops2")
    services_reserveops.verify_inverter_spare_stock(engine, "r9reserveops2", "boss")
    make_battery_reserve_hold(engine, "r9reserveops3")
    services_reserveops.hold_battery_reserve_hold(engine, "r9reserveops3", "boss")
    make_contingency_reserve_fund(engine, "r9reserveops4")
    services_reserveops.accept_contingency_reserve_fund(engine, "r9reserveops4", "boss")
    make_reserve_capacity_bid(engine, "r9reserveops5")
    services_reserveops.submit_reserve_capacity_bid(engine, "r9reserveops5", "boss")
    make_genset_fuel_reserve(engine, "r9reserveops6")
    services_reserveops.verify_genset_fuel_reserve(engine, "r9reserveops6", "boss")
    make_cleaning_water_reserve(engine, "r9reserveops7")
    services_reserveops.verify_cleaning_water_reserve(engine, "r9reserveops7", "boss")
    make_crew_reserve_roster(engine, "r9reserveops8")
    services_reserveops.confirm_crew_reserve_roster(engine, "r9reserveops8", "boss")
    make_reserve_replacement_schedule(engine, "r9reserveops9")
    services_reserveops.complete_reserve_replacement_schedule(engine, "r9reserveops9", "boss")
    make_insurance_reserve_estimate(engine, "r9reserveops10")
    services_reserveops.accept_insurance_reserve_estimate(engine, "r9reserveops10", "boss")


def test_reserveops_book_values(seeded_engine: Engine, store: Store) -> None:
    _seed_reserveops(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "reserveops", "2027-12-31")
    assert book["spare_modules_held"] == 320
    assert book["inverter_stock_cents"] == 6840000
    assert book["battery_mwh_held"] == 18
    assert book["contingency_fund_cents"] == 12500000
    assert book["reserve_bid_cents"] == 1560000
    assert book["fuel_litres_held"] == 4200
    assert book["reserve_tank_litres"] == 28000
    assert book["technicians_on_call"] == 9
    assert book["reserve_schedule_cents"] == 4310000
    assert book["insurance_reserve_cents"] == 8800000


def test_reserveops_checks_clean_then_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_reserveops(seeded_engine)
    assert_checks_clean(
        store,
        (
            "verified_spare_modules_short",
            "verified_inverter_spares_short",
            "held_battery_charge_below_floor",
            "accepted_contingency_fund_short",
            "submitted_reserve_bid_over",
            "verified_fuel_reserve_short",
            "verified_water_reserve_short",
            "confirmed_crew_reserve_short",
            "completed_reserve_replacement_short",
            "accepted_insurance_reserve_short",
        ),
    )
    store.execute("UPDATE spare_module_reserve SET modules_held = 210 WHERE id = 'r9reserveops1'")
    assert "verified_spare_modules_short" in failing_checks(store)


def test_reserveops_duplicate_refused(seeded_engine: Engine) -> None:
    assert_duplicate(
        seeded_engine, make_spare_module_reserve, "r9reserveops1", "spare_module_reserve"
    )
    assert_duplicate(
        seeded_engine, make_inverter_spare_stock, "r9reserveops2", "inverter_spare_stock"
    )
    assert_duplicate(
        seeded_engine, make_battery_reserve_hold, "r9reserveops3", "battery_reserve_hold"
    )
    assert_duplicate(
        seeded_engine, make_contingency_reserve_fund, "r9reserveops4", "contingency_reserve_fund"
    )
    assert_duplicate(
        seeded_engine, make_reserve_capacity_bid, "r9reserveops5", "reserve_capacity_bid"
    )
    assert_duplicate(
        seeded_engine, make_genset_fuel_reserve, "r9reserveops6", "genset_fuel_reserve"
    )
    assert_duplicate(
        seeded_engine, make_cleaning_water_reserve, "r9reserveops7", "cleaning_water_reserve"
    )
    assert_duplicate(
        seeded_engine, make_crew_reserve_roster, "r9reserveops8", "crew_reserve_roster"
    )
    assert_duplicate(
        seeded_engine,
        make_reserve_replacement_schedule,
        "r9reserveops9",
        "reserve_replacement_schedule",
    )
    assert_duplicate(
        seeded_engine,
        make_insurance_reserve_estimate,
        "r9reserveops10",
        "insurance_reserve_estimate",
    )


def test_reserveops_cli_report(run_cli: RunCli) -> None:
    assert_book_cli(
        run_cli,
        "reserveops",
        (
            "spare_module_reserve",
            "inverter_spare_stock",
            "battery_reserve_hold",
            "contingency_reserve_fund",
            "reserve_capacity_bid",
            "genset_fuel_reserve",
            "cleaning_water_reserve",
            "crew_reserve_roster",
            "reserve_replacement_schedule",
            "insurance_reserve_estimate",
        ),
        (
            "spare_modules_held",
            "inverter_stock_cents",
            "battery_mwh_held",
            "contingency_fund_cents",
            "reserve_bid_cents",
            "fuel_litres_held",
            "reserve_tank_litres",
            "technicians_on_call",
            "reserve_schedule_cents",
            "insurance_reserve_cents",
        ),
    )
