"""Performance assessment, overdue sweep and expiry sweep."""

from solarline import services
from solarline.engine import Engine
from tests.conftest import (
    make_invoice,
    make_meter_reading,
    make_survey,
    make_warranty,
    make_yield_estimate,
)


def test_underperformance_raises_alert(seeded_engine: Engine) -> None:
    make_survey(seeded_engine)
    make_yield_estimate(seeded_engine, "ye1")
    seeded_engine.transition("yield_estimate", "ye1", "issued", "boss")
    make_meter_reading(seeded_engine, "mr1", reading_on="2027-12-31", energy_wh="8000000")
    result = services.assess_performance(seeded_engine, "site1", "2028-01-15", 8500, "boss")
    assert result["performance_ratio_bp"] == 6890
    assert result["alert_raised"] is True
    alert = seeded_engine.show("monitoring_alert", "perf-site1-2028-01-15", "boss")
    assert alert["kind"] == "underperformance"
    again = services.assess_performance(seeded_engine, "site1", "2028-01-15", 8500, "boss")
    assert again["alert_raised"] is False


def test_performance_unknown_without_estimate(seeded_engine: Engine) -> None:
    result = services.assess_performance(seeded_engine, "site1", "2028-01-15", 8500, "boss")
    assert result["performance_ratio_bp"] is None
    assert result["alert_raised"] is False


def test_overdue_and_expiry_sweeps(seeded_engine: Engine) -> None:
    make_invoice(
        seeded_engine,
        "inv1",
        tax_bp="0",
        total_cents="100.00",
        issued_on="2027-01-01",
        due_on="2027-01-31",
    )
    seeded_engine.transition("invoice", "inv1", "issued", "boss")
    moved = services.overdue_invoices(seeded_engine, "2027-02-15", "boss")
    assert [row["id"] for row in moved] == ["inv1"]
    assert seeded_engine.show("invoice", "inv1", "boss")["state"] == "overdue"
    make_warranty(seeded_engine, "w1")
    expired = services.expire_warranties(seeded_engine, "2027-02-15", "boss")
    assert [row["id"] for row in expired] == ["w1"]
