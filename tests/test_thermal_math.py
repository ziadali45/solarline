"""Exact-value, boundary and refusal tests for thermal arithmetic."""

import pytest

from solarline.errors import InputError
from solarline.thermal_math import (
    cell_temperature_centi_c,
    derated_power_w,
    heatsink_area_mm2,
    required_thermal_resistance_milli_k_per_w,
    temperature_derate_bp,
    temperature_power_change_bp,
)


def test_cell_temperature_at_noct_reference() -> None:
    # NOCT 45 at 800 W/m2 and 25 ambient: 25 + (45 - 20) = 50 degrees.
    assert cell_temperature_centi_c(2500, 800, 4500) == 5000


def test_cell_temperature_scales_with_irradiance() -> None:
    # Half the reference irradiance gives half the reference rise.
    assert cell_temperature_centi_c(2000, 400, 4500) == 3250
    # 27-degree reference rise at 1000 W/m2: 30 + 33.75 degrees.
    assert cell_temperature_centi_c(3000, 1000, 4700) == 6375


def test_cell_temperature_boundaries() -> None:
    assert cell_temperature_centi_c(2500, 0, 4500) == 2500
    assert cell_temperature_centi_c(-1000, 800, 4500) == 1500


def test_power_change_exact_values() -> None:
    # 40 degrees above rating at 40 bp per degree loses 1600 bp.
    assert temperature_power_change_bp(6500, 40) == -1600
    # 20 degrees below rating gains 800 bp.
    assert temperature_power_change_bp(500, 40) == 800


def test_power_change_at_rating_point() -> None:
    assert temperature_power_change_bp(2500, 40) == 0
    assert temperature_power_change_bp(6500, 0) == 0


def test_derate_books_only_heat_loss() -> None:
    assert temperature_derate_bp(6500, 40) == 1600
    assert temperature_derate_bp(2500, 40) == 0
    assert temperature_derate_bp(1000, 40) == 0


def test_derated_power_exact_values() -> None:
    # 400 W nameplate less 1600 bp in heat; plus 800 bp in cold.
    assert derated_power_w(400, 6500, 40) == 336
    assert derated_power_w(400, 500, 40) == 432
    assert derated_power_w(400, 2500, 40) == 400


def test_required_thermal_resistance_exact_values() -> None:
    # 45-degree budget over 50 W is 0.9 K/W = 900 milli-K/W.
    assert required_thermal_resistance_milli_k_per_w(4000, 8500, 50) == 900
    # 60-degree budget over 120 W is 0.5 K/W.
    assert required_thermal_resistance_milli_k_per_w(2500, 8500, 120) == 500


def test_required_thermal_resistance_floors() -> None:
    # 1000 centi-degrees over 3 W: 10000 / 3 floors to 3333.
    assert required_thermal_resistance_milli_k_per_w(2500, 3500, 3) == 3333


def test_heatsink_area_exact_values() -> None:
    # 50 W at 500 W/m2 needs a tenth of a square metre.
    assert heatsink_area_mm2(50, 500) == 100000
    assert heatsink_area_mm2(51, 500) == 102000


def test_heatsink_area_rounds_up() -> None:
    # 1 W at 3 W/m2 is 333333.33 mm2; a sink is never rounded down.
    assert heatsink_area_mm2(1, 3) == 333334


def test_hotter_cell_always_derates_more() -> None:
    derates = [temperature_derate_bp(cell, 40) for cell in (4500, 5500, 6500)]
    assert derates == [800, 1200, 1600]


def test_sizing_answers_agree_on_the_budget() -> None:
    # A 900 milli-K/W ceiling over a 45-degree budget carries 50 W,
    # and 50 W at 500 W/m2 needs 100000 mm2 of fin.
    resistance = required_thermal_resistance_milli_k_per_w(4000, 8500, 50)
    assert 4500 * 10 // resistance == 50
    assert heatsink_area_mm2(50, 500) == 100000


@pytest.mark.parametrize(
    ("call", "code"),
    [
        (lambda: cell_temperature_centi_c(2500, -1, 4500), "bad_value"),
        (lambda: cell_temperature_centi_c(2500, 1501, 4500), "bad_value"),
        (lambda: cell_temperature_centi_c(2500, 800, 2000), "bad_value"),
        (lambda: cell_temperature_centi_c(None, 800, 4500), "bad_value"),
        (lambda: cell_temperature_centi_c(2500, None, 4500), "bad_value"),
        (lambda: temperature_power_change_bp(6500, -1), "negative_coefficient_bp_per_degree"),
        (lambda: temperature_power_change_bp(6500, 501), "bad_value"),
        (lambda: temperature_derate_bp(99999, 40), "bad_value"),
        (lambda: derated_power_w(0, 6500, 40), "non_positive_nameplate_w"),
        (lambda: derated_power_w(-400, 6500, 40), "non_positive_nameplate_w"),
        (lambda: required_thermal_resistance_milli_k_per_w(8500, 8500, 50), "no_thermal_headroom"),
        (lambda: required_thermal_resistance_milli_k_per_w(9000, 8500, 50), "no_thermal_headroom"),
        (
            lambda: required_thermal_resistance_milli_k_per_w(4000, 8500, 0),
            "non_positive_dissipated_w",
        ),
        (lambda: heatsink_area_mm2(0, 500), "non_positive_dissipated_w"),
        (lambda: heatsink_area_mm2(50, 0), "non_positive_heat_flux_w_per_m2"),
        (lambda: heatsink_area_mm2(None, 500), "bad_value"),
    ],
)
def test_refusals_carry_stable_codes(call, code) -> None:
    with pytest.raises(InputError) as raised:
        call()
    assert raised.value.code == code
