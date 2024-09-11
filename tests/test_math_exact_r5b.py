"""Exact worked examples for demand, carbon and certificate areas."""

from solarline import ancillary_services_math as ancillary
from solarline import carbon_credit_math as carbon
from solarline import demand_charge_math as demand
from solarline import green_certificate_math as green


def test_demand_charge_worked_example() -> None:
    # Billed demand is the greater of peak and contracted minimum.
    assert demand.billed_demand_w(500_000, 400_000) == 500_000
    assert demand.billed_demand_w(300_000, 400_000) == 400_000
    # 500 kW billed at 12.00 per kW-month.
    assert demand.monthly_demand_charge_cents(500_000, 1200) == 600_000
    # An 80% ratchet on a 600 kW historic peak floors billing at 480 kW.
    assert demand.ratchet_demand_w(400_000, 600_000, 8000) == 480_000
    # Shaving 20% off a 500 kW peak leaves 400 kW.
    assert demand.peak_after_shaving_w(500_000, 2000) == 400_000
    assert demand.required_shaving_w(500_000, 400_000) == 100_000
    # The shaved 100 kW saves 100 x 12.00 a month.
    assert demand.shaving_savings_cents(500_000, 400_000, 1200) == 120_000
    # Holding 100 kW of shaving for 90 minutes needs 150 kWh.
    assert demand.battery_shaving_energy_wh(100_000, 90) == 150_000
    assert demand.demand_load_factor_bp(250_000, 500_000) == 5000
    assert demand.demand_load_factor_bp(0, 0) is None


def test_carbon_credit_worked_example() -> None:
    # One credit is one tonne; 12,500 kg avoided is 12 whole credits
    # before any buffer withholding is applied by the caller.
    assert carbon.credits_to_offset_kg(12_500) == 13
    assert carbon.credit_balance_credits(100, 37) == 63
    # 63 credits sold at 45.00 each.
    assert carbon.credit_revenue_cents(63, 4500) == 283_500
    assert carbon.buffer_withheld_credits(100, 2000) == 20
    assert carbon.buffer_release_credits(20, 5000) == 10


def test_green_certificate_worked_example() -> None:
    # One certificate per megawatt-hour generated.
    assert green.certificates_issued(12_500_000) == 12
    assert green.certificate_coverage_bp(12, 20) == 6000
    assert green.certificate_coverage_bp(0, 0) is None
    assert green.certificate_shortfall(20, 12) == 8
    assert green.certificates_to_buy(20, 12, 0) == 8
    assert green.banked_surplus_certificates(25, 20) == 5
    # Twelve certificates sold at 18.50 each.
    assert green.certificate_revenue_cents(12, 1850) == 22_200


def test_ancillary_services_worked_example() -> None:
    # 200 kW activated for 30 minutes delivers 100 kWh.
    assert ancillary.activation_energy_wh(200_000, 30) == 100_000
    assert ancillary.headroom_after_reserve_w(1_000_000, 200_000) == 800_000
    assert ancillary.ancillary_availability_bp(95, 100) == 9500
    assert ancillary.ancillary_availability_bp(0, 0) is None
    assert ancillary.net_ancillary_revenue_cents(100_000, 5000, 2000) == 93_000
