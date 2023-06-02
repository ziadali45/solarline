"""Performance assessment, overdue sweep and expiry sweep."""

from solarline import services
from solarline.engine import Engine
from tests.conftest import create, make_survey


def test_underperformance_raises_alert(seeded_engine: Engine) -> None:
    make_survey(seeded_engine)
    create(
        seeded_engine,
        "yield_estimate",
        "ye1",
        site_id="site1",
        survey_id="sv1",
        capacity_w="10000",
        specific_yield_wh_per_w="1500",
        system_loss_bp="1400",
        annual_yield_wh="11610000",
        confidence_bp="9000",
    )
    seeded_engine.transition("yield_estimate", "ye1", "issued", "boss")
    create(
        seeded_engine,
        "meter_reading",
        "mr1",
        site_id="site1",
        channel="generation",
        reading_on="2027-12-31",
        energy_wh="8000000",
        quality="measured",
    )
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
    create(
        seeded_engine,
        "invoice",
        "inv1",
        customer_id="acme",
        number="INV-001",
        subtotal_cents="100.00",
        tax_bp="0",
        total_cents="100.00",
        issued_on="2027-01-01",
        due_on="2027-01-31",
    )
    seeded_engine.transition("invoice", "inv1", "issued", "boss")
    moved = services.overdue_invoices(seeded_engine, "2027-02-15", "boss")
    assert [row["id"] for row in moved] == ["inv1"]
    assert seeded_engine.show("invoice", "inv1", "boss")["state"] == "overdue"
    create(
        seeded_engine,
        "warranty",
        "w1",
        site_id="site1",
        component="panel",
        manufacturer="Helios",
        starts_on="2020-01-01",
        expires_on="2025-01-01",
        cover_limit_cents="100.00",
    )
    expired = services.expire_warranties(seeded_engine, "2027-02-15", "boss")
    assert [row["id"] for row in expired] == ["w1"]
