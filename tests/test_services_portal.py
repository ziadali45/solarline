"""Portal export generation, access expiry and the portal book."""

import pytest

from solarline import reports, services_portal
from solarline.engine import Engine
from solarline.errors import RefusalError
from solarline.store import Store
from tests.conftest import create, make_meter_reading, seed_active_portal


def _active(engine: Engine) -> None:
    seed_active_portal(engine)


def _export(
    engine: Engine,
    export_id: str = "pe1",
    site_id: str | None = None,
    start: str = "2027-03-01",
    end: str = "2027-03-31",
) -> dict[str, object]:
    """One March generation export for acme, the shape every case varies."""
    return services_portal.generate_export(
        engine, export_id, "acme", site_id, "generation", start, end, "2027-04-02", "boss"
    )


def test_generate_export_counts_and_checksums(seeded_engine: Engine) -> None:
    _active(seeded_engine)
    make_meter_reading(seeded_engine)
    export = _export(seeded_engine, site_id="site1")
    assert export["state"] == "generated"
    assert export["row_count"] == 1
    assert str(export["checksum"]).startswith("sha256:")


def test_export_without_access_refused(seeded_engine: Engine) -> None:
    with pytest.raises(RefusalError) as caught:
        _export(seeded_engine)
    assert caught.value.code == "no_active_portal_access"


def test_inverted_period_refused(seeded_engine: Engine) -> None:
    _active(seeded_engine)
    with pytest.raises(RefusalError) as caught:
        _export(seeded_engine, start="2027-03-31", end="2027-03-01")
    assert caught.value.code == "period_inverted"


def test_expire_access_and_book(seeded_engine: Engine, store: Store) -> None:
    _active(seeded_engine)
    result = services_portal.expire_portal_access(seeded_engine, "2028-05-01", "boss")
    assert result["expired"] == ["pa1"]
    book = reports.run_report(store, seeded_engine.catalog, "portal", "2028-05-01")
    assert book["access_by_scope"][0]["state"] == "expired"
    assert book["download_rate_bp"] is None


def test_export_scoped_to_customer(seeded_engine: Engine) -> None:
    _active(seeded_engine)
    make_meter_reading(seeded_engine)
    create(
        seeded_engine,
        "customer",
        "other",
        name="Other",
        kind="residential",
        email="other@example.com",
        credit_limit_cents="0",
    )
    create(
        seeded_engine,
        "site",
        "site2",
        customer_id="other",
        address="2 Other Way",
        latitude_microdeg="0",
        longitude_microdeg="0",
        mounting="ground",
        usable_area_m2="100",
        grid_region="south",
    )
    make_meter_reading(seeded_engine, "mr-other", site_id="site2")
    export = _export(seeded_engine, export_id="pe-scoped")
    assert export["row_count"] == 1
