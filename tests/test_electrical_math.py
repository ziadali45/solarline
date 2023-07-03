"""String sizing and cable-loss arithmetic."""

import pytest

from solarline.electrical_math import (
    cable_loss_bp,
    clipping_loss_wh,
    cold_voc_mv,
    dc_ac_ratio_bp,
    fuse_rating_a,
    max_series_panels,
    parallel_isc_ma,
    string_voc_mv,
)
from solarline.errors import InputError


def test_string_voltage_and_limit() -> None:
    assert string_voc_mv(49800, 18) == 896400
    assert max_series_panels(1000, 49800) == 20
    assert string_voc_mv(49800, 20) <= 1_000_000


def test_cold_voltage_rises() -> None:
    # 27 bp per degree, 20 degrees below rating: +5.4 percent.
    assert cold_voc_mv(49800, 27, 20) == 52489
    with pytest.raises(InputError):
        cold_voc_mv(49800, 27, -1)


def test_parallel_current_and_ratio() -> None:
    assert parallel_isc_ma(13900, 3) == 41700
    assert dc_ac_ratio_bp(12000, 10000) == 12000


def test_cable_loss_and_fuse() -> None:
    # 30 m run, 10 A, 4 mohm/m, 400 V: drop 2.4 V = 60 bp.
    assert cable_loss_bp(30, 10, 4, 400) == 60
    assert fuse_rating_a(13900, 15600) == 22


def test_clipping_only_when_oversized() -> None:
    assert clipping_loss_wh(9000, 10000, 500) == 0
    assert clipping_loss_wh(12000, 10000, 500) == 10000
