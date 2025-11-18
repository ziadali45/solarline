"""Batch field guards preserve single-field codes and order."""

from solarline import validation
from tests.conftest import assert_input_error


def test_non_negative_fields_accept_zero_and_positive() -> None:
    validation.require_non_negative_fields(area_m2=0, panels=12, watts=450)


def test_non_negative_fields_refuse_first_negative_in_order() -> None:
    with assert_input_error("negative_panels"):
        validation.require_non_negative_fields(area_m2=5, panels=-1, watts=-2)


def test_positive_fields_refuse_zero_with_field_code() -> None:
    with assert_input_error("non_positive_spacing_mm"):
        validation.require_positive_fields(rows=4, spacing_mm=0)


def test_positive_fields_accept_positive_values() -> None:
    validation.require_positive_fields(rows=1, spacing_mm=250)


def test_bp_fields_accept_band_edges() -> None:
    validation.require_bp_fields(efficiency_bp=0, availability_bp=10_000)


def test_bp_fields_refuse_above_full_band() -> None:
    with assert_input_error("bad_value"):
        validation.require_bp_fields(efficiency_bp=10_001)


def test_bp_fields_refuse_negative_with_field_code() -> None:
    with assert_input_error("negative_loss_bp"):
        validation.require_bp_fields(loss_bp=-1)
