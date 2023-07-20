"""Exact-value tests for commissioning test arithmetic."""

import pytest

from solarline.commissioning_math import (
    earth_continuity_limit_milliohms,
    handover_defect_density_bp,
    insulation_test_pass_margin_kohms,
    iv_curve_fill_factor_bp,
    labelling_completeness_bp,
    polarity_voltage_expectation_mv,
    punch_list_closure_bp,
    retest_interval_days,
    string_current_balance_bp,
    string_test_coverage_bp,
    thermography_delta_is_adequate,
    torque_sample_pass_rate_bp,
)
from solarline.errors import InputError


def test_insulation_test_pass_margin_kohms() -> None:
    assert insulation_test_pass_margin_kohms(1500, 1000) == 500
    assert insulation_test_pass_margin_kohms(800, 1000) == -200
    assert insulation_test_pass_margin_kohms(1000, 1000) == 0
    with pytest.raises(InputError):
        insulation_test_pass_margin_kohms(1500, 0)
    with pytest.raises(InputError):
        insulation_test_pass_margin_kohms(-1, 1000)


def test_earth_continuity_limit_milliohms() -> None:
    assert earth_continuity_limit_milliohms(25, 40, 100) == 1100
    assert earth_continuity_limit_milliohms(1, 0, 0) == 0
    with pytest.raises(InputError):
        earth_continuity_limit_milliohms(0, 40, 100)
    with pytest.raises(InputError):
        earth_continuity_limit_milliohms(25, -40, 100)
    with pytest.raises(InputError):
        earth_continuity_limit_milliohms(25, 40, -100)


def test_polarity_voltage_expectation_mv() -> None:
    assert polarity_voltage_expectation_mv(20, 41_000, 1000) == 738_000
    assert polarity_voltage_expectation_mv(20, 41_000, 0) == 820_000
    assert polarity_voltage_expectation_mv(20, 41_000, 10_000) == 0
    with pytest.raises(InputError):
        polarity_voltage_expectation_mv(0, 41_000, 1000)
    with pytest.raises(InputError):
        polarity_voltage_expectation_mv(20, 41_000, 10_001)


def test_string_current_balance_bp() -> None:
    assert string_current_balance_bp([8000, 10_000, 9000]) == 8000
    assert string_current_balance_bp([9000, 9000]) == 10_000
    assert string_current_balance_bp([0, 0, 0]) is None
    with pytest.raises(InputError):
        string_current_balance_bp([])
    with pytest.raises(InputError):
        string_current_balance_bp([8000, -1])


def test_iv_curve_fill_factor_bp() -> None:
    assert iv_curve_fill_factor_bp(75, 10_000, 10_000) == 7500
    assert iv_curve_fill_factor_bp(400, 41_000, 13_000) == 7504
    assert iv_curve_fill_factor_bp(0, 0, 0) is None
    assert iv_curve_fill_factor_bp(100, 10_000, 10_000) == 10_000
    with pytest.raises(InputError):
        iv_curve_fill_factor_bp(101, 10_000, 10_000)
    with pytest.raises(InputError):
        iv_curve_fill_factor_bp(75, 0, 10_000)
    with pytest.raises(InputError):
        iv_curve_fill_factor_bp(75, 10_000, -1)


def test_thermography_delta_is_adequate() -> None:
    assert thermography_delta_is_adequate(1500, 2000) is True
    assert thermography_delta_is_adequate(2000, 2000) is True
    assert thermography_delta_is_adequate(2001, 2000) is False
    with pytest.raises(InputError):
        thermography_delta_is_adequate(-1, 2000)


def test_torque_sample_pass_rate_bp() -> None:
    assert torque_sample_pass_rate_bp(47, 50) == 9400
    assert torque_sample_pass_rate_bp(50, 50) == 10_000
    assert torque_sample_pass_rate_bp(0, 0) is None
    with pytest.raises(InputError):
        torque_sample_pass_rate_bp(51, 50)


def test_labelling_completeness_bp() -> None:
    assert labelling_completeness_bp(180, 200) == 9000
    assert labelling_completeness_bp(200, 200) == 10_000
    assert labelling_completeness_bp(0, 0) is None
    with pytest.raises(InputError):
        labelling_completeness_bp(201, 200)
    with pytest.raises(InputError):
        labelling_completeness_bp(-1, 200)


def test_handover_defect_density_bp() -> None:
    assert handover_defect_density_bp(12, 200) == 600
    assert handover_defect_density_bp(250, 200) == 12_500
    assert handover_defect_density_bp(0, 0) is None
    with pytest.raises(InputError):
        handover_defect_density_bp(5, 0)
    with pytest.raises(InputError):
        handover_defect_density_bp(-1, 200)


def test_punch_list_closure_bp() -> None:
    assert punch_list_closure_bp(36, 40) == 9000
    assert punch_list_closure_bp(40, 40) == 10_000
    assert punch_list_closure_bp(0, 0) is None
    with pytest.raises(InputError):
        punch_list_closure_bp(41, 40)


def test_string_test_coverage_bp() -> None:
    assert string_test_coverage_bp(95, 100) == 9500
    assert string_test_coverage_bp(0, 100) == 0
    assert string_test_coverage_bp(0, 0) is None
    with pytest.raises(InputError):
        string_test_coverage_bp(101, 100)


def test_retest_interval_days() -> None:
    assert retest_interval_days(90, 2000) == 72
    assert retest_interval_days(90, 0) == 90
    assert retest_interval_days(90, 10_000) == 0
    with pytest.raises(InputError):
        retest_interval_days(0, 2000)
    with pytest.raises(InputError):
        retest_interval_days(90, 10_001)
