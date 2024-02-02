"""Exact-value, boundary and refusal tests for soiling arithmetic."""

import pytest

from solarline.errors import InputError
from solarline.soiling_math import (
    average_soiling_loss_bp,
    cleaning_cycle_cost_cents,
    optimal_cleaning_interval_days,
    rain_recovery_bp,
    soiling_after_rain_bp,
    soiling_loss_bp,
)


def test_soiling_loss_exact_values() -> None:
    # Load 75 * 20 = 1500 equals the ceiling, so loss is half of it.
    assert soiling_loss_bp(75, 20, 1500) == 750
    # 2000 * 600 / 2600 = 461.53, floored.
    assert soiling_loss_bp(30, 20, 2000) == 461


def test_soiling_loss_boundaries() -> None:
    assert soiling_loss_bp(0, 20, 1500) == 0
    assert soiling_loss_bp(30, 0, 1500) == 0
    assert soiling_loss_bp(30, 20, 0) == 0


def test_soiling_loss_approaches_but_never_reaches_ceiling() -> None:
    assert soiling_loss_bp(365, 20, 1500) == 1244
    assert soiling_loss_bp(3650, 20, 1500) < 1500


def test_soiling_loss_grows_with_days() -> None:
    losses = [soiling_loss_bp(days, 20, 1500) for days in (10, 30, 90)]
    assert losses == sorted(losses)
    assert len(set(losses)) == 3


def test_average_loss_exact_values() -> None:
    # Ramp to 30 * 20 = 600 bp averages 300 bp over the cycle.
    assert average_soiling_loss_bp(30, 20) == 300
    assert average_soiling_loss_bp(1, 20) == 10
    assert average_soiling_loss_bp(30, 0) == 0


def test_average_loss_at_model_limit() -> None:
    # End loss of exactly the whole output is still inside the model.
    assert average_soiling_loss_bp(500, 20) == 5000


def test_cycle_cost_exact_values() -> None:
    # Fee 5000 plus 10000 * 300 * 30 / 10000 = 9000 lost yield.
    assert cleaning_cycle_cost_cents(30, 10000, 20, 5000) == 14000
    # Fee 5000 plus 10000 * 100 * 10 / 10000 = 1000 lost yield.
    assert cleaning_cycle_cost_cents(10, 10000, 20, 5000) == 6000


def test_cycle_cost_free_cleaning() -> None:
    assert cleaning_cycle_cost_cents(10, 10000, 20, 0) == 1000
    assert cleaning_cycle_cost_cents(10, 0, 20, 5000) == 5000


def test_optimal_interval_exact_value() -> None:
    # Cost per day is 5000/days + 10*days, minimised at 22 days.
    assert optimal_cleaning_interval_days(10000, 20, 5000, 365) == 22


def test_optimal_interval_free_cleaning_cleans_daily() -> None:
    assert optimal_cleaning_interval_days(10000, 20, 0, 365) == 1


def test_optimal_interval_expensive_cleaning_waits() -> None:
    # A costly crew and low yield value push past the search bound.
    assert optimal_cleaning_interval_days(100, 20, 50000, 365) == 365
    assert optimal_cleaning_interval_days(10000, 20, 5000, 7) == 7


def test_rain_residue_exact_values() -> None:
    # Wash strength 10 * 1000 = 10000 halves the loss.
    assert soiling_after_rain_bp(1200, 10, 1000) == 600
    # 1200 * 10000 / 15000 = 800.
    assert soiling_after_rain_bp(1200, 5, 1000) == 800


def test_rain_recovery_sums_with_residue() -> None:
    assert rain_recovery_bp(1200, 10, 1000) == 600
    residue = soiling_after_rain_bp(1200, 3, 700)
    assert rain_recovery_bp(1200, 3, 700) + residue == 1200


def test_rain_boundaries() -> None:
    assert soiling_after_rain_bp(1200, 0, 1000) == 1200
    assert rain_recovery_bp(1200, 0, 1000) == 0
    assert soiling_after_rain_bp(0, 25, 1000) == 0


@pytest.mark.parametrize(
    ("call", "code"),
    [
        (lambda: soiling_loss_bp(-1, 20, 1500), "negative_days_since_cleaning"),
        (lambda: soiling_loss_bp(30, -1, 1500), "negative_rate_bp_per_day"),
        (lambda: soiling_loss_bp(30, 1001, 1500), "bad_value"),
        (lambda: soiling_loss_bp(30, 20, 10001), "bad_value"),
        (lambda: soiling_loss_bp(None, 20, 1500), "bad_value"),
        (lambda: average_soiling_loss_bp(0, 20), "non_positive_interval_days"),
        (lambda: average_soiling_loss_bp(501, 20), "bad_value"),
        (lambda: cleaning_cycle_cost_cents(30, -1, 20, 5000), "negative_daily_yield_value_cents"),
        (lambda: cleaning_cycle_cost_cents(30, 10000, 20, -1), "negative_cleaning_cost_cents"),
        (lambda: optimal_cleaning_interval_days(10000, 20, 5000, 0), "bad_value"),
        (lambda: optimal_cleaning_interval_days(10000, 20, None, 365), "bad_value"),
        (lambda: soiling_after_rain_bp(10001, 10, 1000), "bad_value"),
        (lambda: soiling_after_rain_bp(1200, -1, 1000), "negative_rainfall_mm"),
        (lambda: rain_recovery_bp(1200, 10, -1), "negative_wash_bp_per_mm"),
    ],
)
def test_refusals_carry_stable_codes(call, code) -> None:
    with pytest.raises(InputError) as raised:
        call()
    assert raised.value.code == code
