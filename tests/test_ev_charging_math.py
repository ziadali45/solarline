"""Exact-value, boundary and refusal tests for EV charging arithmetic."""

from solarline.ev_charging_math import (
    avoided_cost_cents,
    charge_minutes_needed,
    cost_per_100km_cents,
    grid_energy_wh,
    load_managed_power_w,
    max_chargers,
    panel_headroom_w,
    payback_sessions,
    range_km_x10,
    required_charger_w,
    session_cost_cents,
    session_energy_wh,
    soc_gain_bp,
    solar_share_bp,
    utilisation_bp,
)
from tests.conftest import refuses


def test_session_energy_applies_efficiency_after_gross() -> None:
    assert session_energy_wh(7400, 120, 9200) == 13616
    assert session_energy_wh(7000, 90, 9000) == 9450
    assert session_energy_wh(1000, 1, 10000) == 16
    assert session_energy_wh(7400, 0, 9200) == 0
    refuses(lambda: session_energy_wh(7400, 120, 10001))
    refuses(lambda: session_energy_wh(0, 120, 9200))


def test_charge_minutes_rounds_up() -> None:
    assert charge_minutes_needed(13616, 7400, 9200) == 120
    assert charge_minutes_needed(10001, 7000, 10000) == 86
    assert charge_minutes_needed(0, 7000, 10000) == 0
    refuses(lambda: charge_minutes_needed(1000, 7000, 0))
    refuses(lambda: charge_minutes_needed(1000, 0, 9000))


def test_session_cost_energy_plus_fee() -> None:
    assert session_cost_cents(40000, 35, 150) == 1550
    assert session_cost_cents(12345, 33, 0) == 407
    assert session_cost_cents(0, 35, 150) == 150
    refuses(lambda: session_cost_cents(40000, 35, -1))


def test_cost_per_100km_and_range() -> None:
    assert cost_per_100km_cents(180, 35) == 630
    assert cost_per_100km_cents(150, 0) == 0
    refuses(lambda: cost_per_100km_cents(0, 35))
    assert range_km_x10(40000, 180) == 2222
    assert range_km_x10(0, 180) == 0
    refuses(lambda: range_km_x10(40000, 0))


def test_required_charger_rounds_up() -> None:
    assert required_charger_w(30000, 240, 9200) == 8153
    assert required_charger_w(28000, 240, 10000) == 7000
    refuses(lambda: required_charger_w(30000, 0, 9200))
    refuses(lambda: required_charger_w(30000, 240, 0))


def test_panel_headroom_is_signed() -> None:
    assert panel_headroom_w(20000, 9000, 7400) == 3600
    assert panel_headroom_w(16400, 9000, 7400) == 0
    assert panel_headroom_w(15000, 9000, 7400) == -1400
    refuses(lambda: panel_headroom_w(-1, 9000, 7400))


def test_max_chargers_with_diversity() -> None:
    assert max_chargers(60000, 10000, 7400, 8000) == 8
    assert max_chargers(60000, 10000, 7400, 10000) == 6
    assert max_chargers(10000, 9000, 7400, 10000) == 0
    refuses(lambda: max_chargers(10000, 10001, 7400, 8000))
    refuses(lambda: max_chargers(60000, 10000, 7400, 0))


def test_load_managed_power_under_cap() -> None:
    assert load_managed_power_w(10, 7400, 50000) == 50000
    assert load_managed_power_w(4, 7400, 50000) == 29600
    assert load_managed_power_w(0, 7400, 50000) == 0
    refuses(lambda: load_managed_power_w(4, 0, 50000))


def test_solar_share_and_grid_energy() -> None:
    assert solar_share_bp(6000, 15000) == 4000
    assert solar_share_bp(0, 0) is None
    refuses(lambda: solar_share_bp(15001, 15000))
    assert grid_energy_wh(15000, 6000) == 9000
    assert grid_energy_wh(15000, 15000) == 0
    refuses(lambda: grid_energy_wh(15000, 15001))


def test_avoided_cost_is_signed() -> None:
    assert avoided_cost_cents(20000, 35, 10) == 500
    assert avoided_cost_cents(20000, 10, 35) == -500
    assert avoided_cost_cents(20000, 20, 20) == 0
    refuses(lambda: avoided_cost_cents(20000, -1, 10))


def test_utilisation_against_ceiling() -> None:
    assert utilisation_bp(37000, 7400, 10) == 5000
    assert utilisation_bp(74000, 7400, 10) == 10000
    assert utilisation_bp(0, 0, 10) is None
    refuses(lambda: utilisation_bp(74001, 7400, 10))
    refuses(lambda: utilisation_bp(0, 7400, 0))


def test_payback_sessions_unknown_without_saving() -> None:
    assert payback_sessions(150000, 750) == 200
    assert payback_sessions(150001, 750) == 201
    assert payback_sessions(150000, 0) is None
    refuses(lambda: payback_sessions(-1, 750))


def test_soc_gain_share_of_battery() -> None:
    assert soc_gain_bp(20000, 50000) == 4000
    assert soc_gain_bp(50000, 50000) == 10000
    assert soc_gain_bp(0, 0) is None
    refuses(lambda: soc_gain_bp(50001, 50000))


def test_sizing_round_trip_covers_the_dwell() -> None:
    # The charger sized for 30 kWh in four hours at 92% efficiency
    # delivers at least that energy inside the dwell, not less.
    charger_w = required_charger_w(30000, 240, 9200)
    assert session_energy_wh(charger_w, 240, 9200) == 30003
    assert charge_minutes_needed(30003, charger_w, 9200) == 240
    assert session_energy_wh(7400, 120, 0) == 0
    refuses(lambda: session_energy_wh(7400, -1, 9200))
