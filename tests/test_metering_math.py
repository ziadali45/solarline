"""Exact-value and refusal tests for revenue metering arithmetic."""

from solarline.metering_math import (
    billing_determinant_wh,
    check_meter_deviation_bp,
    ct_ratio_corrected_wh,
    estimated_read_share_bp,
    interval_completeness_bp,
    loss_adjustment_factor_bp,
    meter_drift_bp_per_year,
    meter_error_bp,
    net_export_wh,
    pulse_constant_energy_wh,
    reconciliation_difference_wh,
    register_rollover_energy_wh,
)
from tests.conftest import refuses


def test_meter_error_sign_separates_over_from_under() -> None:
    assert meter_error_bp(10_200, 10_000) == 200
    assert meter_error_bp(9_800, 10_000) == -200
    assert meter_error_bp(10_000, 10_000) == 0


def test_meter_error_is_unknown_without_a_reference() -> None:
    assert meter_error_bp(0, 0) is None


def test_ct_ratio_scales_secondary_back_to_primary() -> None:
    assert ct_ratio_corrected_wh(1_250, 400, 5) == 100_000
    assert ct_ratio_corrected_wh(100, 100, 100) == 100
    assert ct_ratio_corrected_wh(0, 400, 5) == 0


def test_register_energy_wraps_past_the_dial_maximum() -> None:
    assert register_rollover_energy_wh(900, 100, 999) == 200
    assert register_rollover_energy_wh(999, 0, 999) == 1
    assert register_rollover_energy_wh(100, 900, 999) == 800
    assert register_rollover_energy_wh(500, 500, 999) == 0


def test_interval_completeness_shares_delivered_intervals() -> None:
    assert interval_completeness_bp(95, 100) == 9_500
    assert interval_completeness_bp(48, 48) == 10_000
    assert interval_completeness_bp(0, 48) == 0


def test_interval_completeness_is_unknown_for_empty_periods() -> None:
    assert interval_completeness_bp(0, 0) is None


def test_estimated_share_is_tracked_on_energy_not_reads() -> None:
    assert estimated_read_share_bp(2_500, 10_000) == 2_500
    assert estimated_read_share_bp(1, 3) == 3_333
    assert estimated_read_share_bp(0, 10_000) == 0


def test_estimated_share_is_unknown_without_energy() -> None:
    assert estimated_read_share_bp(0, 0) is None


def test_reconciliation_gap_stays_signed_both_ways() -> None:
    assert reconciliation_difference_wh(10_000, 9_000, 500) == 500
    assert reconciliation_difference_wh(10_000, 9_800, 500) == -300
    assert reconciliation_difference_wh(10_000, 9_500, 500) == 0


def test_net_export_sign_marks_the_net_importer() -> None:
    assert net_export_wh(8_000, 3_000) == 5_000
    assert net_export_wh(3_000, 8_000) == -5_000
    assert net_export_wh(0, 0) == 0


def test_meter_drift_keeps_its_direction_per_year() -> None:
    assert meter_drift_bp_per_year(-50, 150, 4) == 50
    assert meter_drift_bp_per_year(100, -100, 5) == -40
    assert meter_drift_bp_per_year(25, 25, 3) == 0


def test_pulse_constant_converts_flashes_to_energy() -> None:
    assert pulse_constant_energy_wh(1_600, 1_600) == 1_000
    assert pulse_constant_energy_wh(800, 1_600) == 500
    assert pulse_constant_energy_wh(250, 1_000) == 250


def test_check_meter_deviation_is_symmetric_and_signed() -> None:
    assert check_meter_deviation_bp(10_200, 9_800) == 400
    assert check_meter_deviation_bp(9_800, 10_200) == -400
    assert check_meter_deviation_bp(10_000, 10_000) == 0


def test_check_meter_deviation_is_unknown_when_both_silent() -> None:
    assert check_meter_deviation_bp(0, 0) is None


def test_billing_determinant_scales_then_adjusts() -> None:
    assert billing_determinant_wh(1_250, 80, -5_000) == 95_000
    assert billing_determinant_wh(100, 10, 250) == 1_250
    assert billing_determinant_wh(100, 1, 0) == 100


def test_loss_factor_grosses_up_compounded_losses() -> None:
    assert loss_adjustment_factor_bp(0, 0) == 10_000
    assert loss_adjustment_factor_bp(500, 0) == 10_526
    assert loss_adjustment_factor_bp(500, 200) == 10_741
    assert loss_adjustment_factor_bp(1_000, 1_000) == 12_345


def test_out_of_band_metering_readings_are_refused() -> None:
    refuses(lambda: meter_drift_bp_per_year(-5_001, 0, 4))
    refuses(lambda: meter_drift_bp_per_year(0, 5_001, 4))
    refuses(lambda: register_rollover_energy_wh(1_000, 100, 999))
    refuses(lambda: billing_determinant_wh(100, 0, 0))
    refuses(lambda: billing_determinant_wh(100, 10_001, 0))
    refuses(lambda: loss_adjustment_factor_bp(10_000, 0))
    refuses(lambda: reconciliation_difference_wh(10_000, 9_000, 10_001))


def test_impossible_metering_inputs_are_refused() -> None:
    refuses(lambda: meter_error_bp(500, 0))
    refuses(lambda: ct_ratio_corrected_wh(100, 5, 400))
    refuses(lambda: interval_completeness_bp(101, 100))
    refuses(lambda: estimated_read_share_bp(10_001, 10_000))
    refuses(lambda: billing_determinant_wh(100, 1, -101))
    refuses(lambda: pulse_constant_energy_wh(100, 0))
    refuses(lambda: net_export_wh(-1, 0))
