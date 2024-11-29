"""Batch field guards preserve single-field codes and order."""

import pytest

from solarline import errors, validation


def test_non_negative_fields_accept_zero_and_positive() -> None:
    validation.require_non_negative_fields(area_m2=0, panels=12, watts=450)


def test_non_negative_fields_refuse_first_negative_in_order() -> None:
    with pytest.raises(errors.InputError) as caught:
        validation.require_non_negative_fields(area_m2=5, panels=-1, watts=-2)
    assert caught.value.code == "negative_panels"


def test_positive_fields_refuse_zero_with_field_code() -> None:
    with pytest.raises(errors.InputError) as caught:
        validation.require_positive_fields(rows=4, spacing_mm=0)
    assert caught.value.code == "non_positive_spacing_mm"


def test_positive_fields_accept_positive_values() -> None:
    validation.require_positive_fields(rows=1, spacing_mm=250)


def test_bp_fields_accept_band_edges() -> None:
    validation.require_bp_fields(efficiency_bp=0, availability_bp=10_000)


def test_bp_fields_refuse_above_full_band() -> None:
    with pytest.raises(errors.InputError) as caught:
        validation.require_bp_fields(efficiency_bp=10_001)
    assert caught.value.code == "bad_value"


def test_bp_fields_refuse_negative_with_field_code() -> None:
    with pytest.raises(errors.InputError) as caught:
        validation.require_bp_fields(loss_bp=-1)
    assert caught.value.code == "negative_loss_bp"
