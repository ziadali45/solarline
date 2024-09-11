"""Exact worked examples across round-five arithmetic areas.

Each figure is computed by hand from the stated inputs so a formula
change that alters a result fails here even when property tests,
which only bound the answer, still pass.
"""

from solarline import capacity_market_math as capacity
from solarline import energy_arbitrage_math as arbitrage
from solarline import hydrogen_electrolysis_math as hydrogen
from solarline import peer_to_peer_trading_math as peer
from solarline import quality_inspection_math as quality
from solarline import solar_water_heating_math as water
from solarline import wind_uplift_math as wind
from solarline import workforce_scheduling_math as workforce


def test_water_heating_worked_example() -> None:
    # 200 litres lifted 35.0 C needs about 8.14 kWh of heat.
    assert water.daily_hot_water_energy_wh(200, 350) == 8141
    # A day and a half of autonomy on 200 litres a day.
    assert water.tank_volume_litres(200, 15) == 300
    # 5 kWh of backup heat at 30 cents per kWh.
    assert water.backup_cost_cents(5000, 30) == 150
    assert water.backup_energy_wh(10_000, 6500) == 3500
    assert water.solar_fraction_bp(6500, 10_000) == 6500


def test_workforce_worked_example() -> None:
    # Two overtime hours at 60.00 an hour with a 50% premium.
    assert workforce.overtime_premium_cents(120, 6000, 5000) == 6000
    # Five crew on 480-minute shifts with 10% absence.
    assert workforce.available_crew_minutes(5, 480, 1000) == 2160
    assert workforce.idle_minutes(480, 360, 60) == 60
    assert workforce.crew_utilisation_bp(360, 480) == 7500
    assert workforce.crews_needed(2000, 480) == 5


def test_wind_worked_example() -> None:
    assert wind.velocity_pressure_newtons_per_m2(20) == 240
    assert wind.total_uplift_newtons(300, 50) == 15_000
    # Uplift 10 kN, dead weight 6 kN, safety factor 1.5.
    assert wind.ballast_needed_newtons(10_000, 6000, 15_000) == 9000
    assert wind.net_uplift_newtons(10_000, 6000) == 4000
    assert wind.fastener_count_required(4000, 900) == 5


def test_arbitrage_worked_example() -> None:
    # Charge 100 kWh at 10 cents, discharge 85 kWh at 25 cents.
    assert arbitrage.charge_cost_cents(100_000, 10) == 1000
    assert arbitrage.discharge_revenue_cents(85_000, 25) == 2125
    assert arbitrage.discharged_wh(100_000, 8500) == 85_000
    assert arbitrage.arbitrage_round_trip_loss_wh(100_000, 8500) == 15_000
    assert arbitrage.price_spread_cents_per_kwh(10, 25) == 15


def test_capacity_market_worked_example() -> None:
    assert capacity.net_capacity_revenue_cents(100_000, 5000, 2000) == 93_000
    assert capacity.market_derated_capacity_w(1_000_000, 8000) == 800_000
    assert capacity.obligation_balance_w(900_000, 1_000_000) == -100_000
    assert capacity.obligation_coverage_bp(900_000, 1_000_000) == 9000
    assert capacity.remaining_obligation_hours(100, 37) == 63


def test_peer_trading_worked_example() -> None:
    # 500 kWh matched at 20 cents per kWh.
    assert peer.trade_value_cents(500_000, 20) == 10_000
    # 5% platform fee, seller carries 60% of it.
    assert peer.platform_fee_cents(10_000, 500) == 500
    assert peer.seller_proceeds_cents(10_000, 500, 6000) == 9700
    assert peer.buyer_total_cents(10_000, 500, 6000) == 10_200
    assert peer.matched_volume_wh(600_000, 500_000) == 500_000


def test_quality_worked_example() -> None:
    # Ninety rework minutes at 60.00 an hour.
    assert quality.rework_cost_cents(90, 6000) == 9000
    assert quality.defect_rate_bp(250, 10_000) == 250
    assert quality.first_pass_yield_bp(9750, 10_000) == 9750
    assert quality.sample_size_for_batch(10_000, 500) == 500
    assert quality.scrap_value_cents(40, 2500) == 100_000


def test_hydrogen_worked_example() -> None:
    assert hydrogen.hydrogen_grams(1_000_000, 7000) == 21_002
    assert hydrogen.hydrogen_kilograms(1_000_000, 7000) == 21
    assert hydrogen.round_trip_efficiency_bp(7000, 5000) == 3500
    assert hydrogen.hydrogen_share_of_output_bp(250_000, 1_000_000) == 2500
