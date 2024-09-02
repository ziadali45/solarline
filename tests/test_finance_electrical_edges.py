"""Finance and electrical edges with hand-checked figures."""

import pytest

from solarline import electrical_math as e
from solarline import errors
from solarline import finance_math as f


def test_quote_total_discount_then_tax() -> None:
    assert f.quote_total_cents(1000000, 1000, 2000) == 1080000
    assert f.quote_total_cents(1000000, 0, 0) == 1000000
    assert f.quote_total_cents(0, 1000, 2000) == 0
    with pytest.raises(errors.InputError):
        f.quote_total_cents(1000, 10001, 0)


def test_line_and_price_per_watt() -> None:
    assert f.line_total_cents(19, 12000) == 228000
    assert f.price_per_watt_cents(1080000, 10000) == 108
    with pytest.raises(errors.InputError):
        f.line_total_cents(0, 12000)


def test_annual_saving_and_payback() -> None:
    saving = f.annual_saving_cents(8000000, 30, 3000000, 8)
    assert saving == 240000 + 24000
    assert f.payback_months(1080000, saving) == 50
    assert f.payback_months(1080000, 0) is None


def test_loan_payment() -> None:
    assert f.loan_payment_cents(120000, 0, 12) == 10000
    payment = f.loan_payment_cents(1000000, 600, 60)
    assert 19000 < payment < 19500
    with pytest.raises(errors.InputError):
        f.loan_payment_cents(1000, 600, 0)


def test_margin() -> None:
    assert f.margin_bp(100000, 70000) == 3000
    assert f.margin_bp(100000, 100000) == 0
    assert f.margin_bp(100000, 110000) == -1000


def test_string_and_cold_voc() -> None:
    assert e.string_voc_mv(49800, 19) == 946200
    assert e.cold_voc_mv(946200, 27, 20) == 997294
    assert e.max_series_panels(1000, 49800) == 20
    with pytest.raises(errors.InputError):
        e.cold_voc_mv(946200, 27, -5)


def test_parallel_and_ratio() -> None:
    assert e.parallel_isc_ma(13900, 2) == 27800
    assert e.dc_ac_ratio_bp(10450, 10000) == 10450
    assert e.dc_ac_ratio_bp(10000, 10000) == 10000


def test_cable_fuse_clipping() -> None:
    assert e.cable_loss_bp(20, 14, 4, 800) == 28
    assert e.fuse_rating_a(13900, 15600) == 22
    assert e.clipping_loss_wh(12000, 10000, 550) == 11000
    assert e.clipping_loss_wh(9000, 10000, 550) == 0
