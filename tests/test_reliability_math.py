"""Availability, MTBF, ageing buckets and SLA arithmetic."""

import pytest

from solarline.errors import InputError
from solarline.reliability_math import (
    age_days,
    ageing_bucket,
    availability_bp,
    mtbf_hours,
    next_due_date,
    sla_met_bp,
    warranty_days_remaining,
)


def test_availability_and_mtbf() -> None:
    assert availability_bp(8600, 8760) == 9817
    with pytest.raises(InputError):
        availability_bp(9000, 8760)
    assert mtbf_hours(10000, 4) == 2500
    assert mtbf_hours(10000, 0) is None


def test_ageing_buckets() -> None:
    assert ageing_bucket(-5) == "not_due"
    assert ageing_bucket(0) == "0_30"
    assert ageing_bucket(45) == "31_60"
    assert ageing_bucket(75) == "61_90"
    assert ageing_bucket(120) == "over_90"
    assert age_days("2027-01-01", "2027-01-31") == 30


def test_sla_and_dates() -> None:
    assert sla_met_bp(9, 10) == 9000
    assert sla_met_bp(0, 0) is None
    assert next_due_date("2027-01-01", 180) == "2027-06-30"
    assert warranty_days_remaining("2037-02-12", "2027-02-12") == 3653
