"""Exact-value and refusal tests for portfolio aggregation arithmetic."""

from solarline.aggregation_math import (
    aggregate_ramp_w_per_minute,
    benchmark_percentile_rank_bp,
    coincident_peak_w,
    curtailment_allocation_wh,
    diversification_benefit_bp,
    fleet_weighted_degradation_bp,
    portfolio_capacity_factor_bp,
    portfolio_yield_variance_proxy_bp,
    reserve_pooling_saving_w,
    site_concentration_hhi_bp,
    top_site_share_bp,
    weighted_availability_bp,
)
from tests.conftest import refuses


def test_capacity_factor_measures_against_flat_out() -> None:
    assert portfolio_capacity_factor_bp(240_000, 10_000, 100) == 2_400
    assert portfolio_capacity_factor_bp(1_000_000, 10_000, 100) == 10_000
    assert portfolio_capacity_factor_bp(0, 10_000, 100) == 0


def test_capacity_factor_is_unknown_without_a_fleet() -> None:
    assert portfolio_capacity_factor_bp(0, 0, 100) is None
    assert portfolio_capacity_factor_bp(0, 10_000, 0) is None


def test_hhi_concentration_falls_as_capacity_spreads() -> None:
    assert site_concentration_hhi_bp((10_000,)) == 10_000
    assert site_concentration_hhi_bp((5_000, 5_000)) == 5_000
    assert site_concentration_hhi_bp((6_000, 3_000, 1_000)) == 4_600


def test_hhi_is_unknown_for_a_capacityless_fleet() -> None:
    assert site_concentration_hhi_bp((0, 0)) is None


def test_weighted_availability_lets_big_sites_count_most() -> None:
    assert weighted_availability_bp((9_000, 1_000), (9_000, 10_000)) == 9_100
    assert weighted_availability_bp((5_000, 5_000), (8_000, 10_000)) == 9_000


def test_weighted_availability_is_unknown_without_capacity() -> None:
    assert weighted_availability_bp((0, 0), (9_000, 9_000)) is None


def test_diversification_benefit_goes_negative_when_correlated() -> None:
    assert diversification_benefit_bp(2_000, 1_500) == 2_500
    assert diversification_benefit_bp(2_000, 2_400) == -2_000
    assert diversification_benefit_bp(2_000, 2_000) == 0


def test_diversification_is_unknown_without_standalone_risk() -> None:
    assert diversification_benefit_bp(0, 0) is None


def test_aggregate_ramp_sign_separates_climb_from_fall() -> None:
    assert aggregate_ramp_w_per_minute((1_000, 2_000), (4_000, 5_000), 10) == 600
    assert aggregate_ramp_w_per_minute((4_000, 5_000), (1_000, 2_000), 10) == -600
    assert aggregate_ramp_w_per_minute((1_000,), (1_000,), 5) == 0


def test_coincident_peak_discounts_staggered_peaks() -> None:
    assert coincident_peak_w((5_000, 4_000, 3_000), 8_000) == 9_600
    assert coincident_peak_w((5_000, 4_000), 10_000) == 9_000
    assert coincident_peak_w((5_000,), 0) == 0


def test_yield_variance_proxy_is_scale_free() -> None:
    assert portfolio_yield_variance_proxy_bp((10_000, 10_000, 10_000)) == 0
    assert portfolio_yield_variance_proxy_bp((8_000, 12_000)) == 400
    assert portfolio_yield_variance_proxy_bp((5_000, 10_000, 15_000)) == 1_666


def test_yield_variance_is_unknown_without_yield() -> None:
    assert portfolio_yield_variance_proxy_bp((0, 0)) is None


def test_top_site_share_names_the_dominant_site() -> None:
    assert top_site_share_bp((6_000, 3_000, 1_000)) == 6_000
    assert top_site_share_bp((7_000,)) == 10_000


def test_top_site_share_is_unknown_without_capacity() -> None:
    assert top_site_share_bp((0, 0)) is None


def test_fleet_degradation_weights_by_energy_yielded() -> None:
    assert fleet_weighted_degradation_bp((90_000, 10_000), (100, 500)) == 140
    assert fleet_weighted_degradation_bp((50_000, 50_000), (200, 400)) == 300


def test_fleet_degradation_is_unknown_without_yield() -> None:
    assert fleet_weighted_degradation_bp((0, 0), (100, 500)) is None


def test_curtailment_splits_pro_rata_by_capacity() -> None:
    assert curtailment_allocation_wh(10_000, 3_000, 10_000) == 3_000
    assert curtailment_allocation_wh(9_000, 10_000, 10_000) == 9_000
    assert curtailment_allocation_wh(10_000, 0, 10_000) == 0


def test_curtailment_is_unknown_without_fleet_capacity() -> None:
    assert curtailment_allocation_wh(0, 0, 0) is None


def test_reserve_pooling_saving_stays_signed() -> None:
    assert reserve_pooling_saving_w((1_000, 800, 600), 1_500) == 900
    assert reserve_pooling_saving_w((1_000, 800), 2_000) == -200
    assert reserve_pooling_saving_w((500,), 500) == 0


def test_percentile_rank_counts_ties_at_half_weight() -> None:
    assert benchmark_percentile_rank_bp(12_000, (8_000, 10_000, 12_000, 14_000)) == 6_250
    assert benchmark_percentile_rank_bp(10_000, (10_000, 10_000)) == 5_000
    assert benchmark_percentile_rank_bp(5_000, (8_000, 10_000)) == 0
    assert benchmark_percentile_rank_bp(15_000, (8_000, 10_000)) == 10_000


def test_mismatched_or_empty_site_series_are_refused() -> None:
    refuses(lambda: weighted_availability_bp((9_000,), (9_000, 9_500)))
    refuses(lambda: aggregate_ramp_w_per_minute((1_000, 2_000), (3_000,), 10))
    refuses(lambda: fleet_weighted_degradation_bp((90_000,), (100, 500)))
    refuses(lambda: site_concentration_hhi_bp(()))
    refuses(lambda: top_site_share_bp(()))
    refuses(lambda: benchmark_percentile_rank_bp(10_000, ()))
    refuses(lambda: reserve_pooling_saving_w((), 500))


def test_impossible_portfolio_inputs_are_refused() -> None:
    refuses(lambda: portfolio_capacity_factor_bp(1_000_001, 10_000, 100))
    refuses(lambda: portfolio_capacity_factor_bp(500, 0, 100))
    refuses(lambda: diversification_benefit_bp(0, 500))
    refuses(lambda: curtailment_allocation_wh(1_000, 11_000, 10_000))
    refuses(lambda: curtailment_allocation_wh(1_000, 0, 0))
    refuses(lambda: weighted_availability_bp((9_000,), (10_001,)))
    refuses(lambda: site_concentration_hhi_bp((5_000, -1)))
