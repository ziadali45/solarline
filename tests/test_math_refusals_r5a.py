"""Round-five arithmetic refuses contradictions with typed errors."""

import pytest

from solarline import errors
from solarline import fleet_logistics_math as fleet
from solarline import solar_desalination_math as desal
from solarline import solar_water_heating_math as water
from solarline import workforce_scheduling_math as workforce
from tests.conftest import assert_input_error


@pytest.mark.parametrize(
    "call",
    [
        lambda: water.daily_hot_water_energy_wh(-1, 300),
        lambda: water.collector_area_dm2(1000, 0, 5000),
        lambda: water.collector_area_dm2(1000, 5000, 10_001),
        lambda: water.solar_fraction_bp(2000, 1000),
        lambda: desal.daily_water_output_litres(1000, 10_001),
        lambda: desal.recovery_ratio_bp(2000, 1000),
        lambda: desal.brine_volume_litres(1000, 2000),
        lambda: workforce.crew_utilisation_bp(2000, 1000),
        lambda: workforce.backlog_days(10, 0),
        lambda: fleet.route_distance_m(-1, 100, 0),
        lambda: fleet.load_factor_bp(2000, 1000),
        lambda: fleet.vehicle_days_needed(10, 0),
    ],
)
def test_thermal_and_operations_refusals(call: object) -> None:
    with assert_input_error():
        call()  # type: ignore[operator]


def test_refusal_codes_are_stable() -> None:
    with pytest.raises(errors.InputError) as caught:
        water.daily_hot_water_energy_wh(-1, 300)
    assert caught.value.code.startswith("negative_")
    with pytest.raises(errors.InputError) as caught:
        workforce.backlog_days(10, 0)
    assert caught.value.code.startswith("non_positive_")
