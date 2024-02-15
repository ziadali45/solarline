"""Portal export generation, access expiry and the portal book."""

import pytest

from solarline import reports, services_portal
from solarline.engine import Engine
from solarline.errors import RefusalError
from solarline.store import Store
from tests.conftest import create, make_meter_reading, seed_active_portal


def _active(engine: Engine) -> None:
    seed_active_portal(engine)


def test_generate_export_counts_and_checksums(seeded_engine: Engine) -> None:
    _active(seeded_engine)
    make_meter_reading(seeded_engine)
    export = services_portal.generate_export(
        seeded_engine,
        "pe1",
        "acme",
        "site1",
        "generation",
        "2027-03-01",
        "2027-03-31",
        "2027-04-02",
        "boss",
    )
    assert export["state"] == "generated"
    assert export["row_count"] == 1
    assert str(export["checksum"]).startswith("sha256:")


def test_export_without_access_refused(seeded_engine: Engine) -> None:
    with pytest.raises(RefusalError) as caught:
        services_portal.generate_export(
            seeded_engine,
            "pe1",
            "acme",
            None,
            "generation",
            "2027-03-01",
            "2027-03-31",
            "2027-04-02",
            "boss",
        )
    assert caught.value.code == "no_active_portal_access"


def test_inverted_period_refused(seeded_engine: Engine) -> None:
    _active(seeded_engine)
    with pytest.raises(RefusalError) as caught:
        services_portal.generate_export(
            seeded_engine,
            "pe1",
            "acme",
            None,
            "generation",
            "2027-03-31",
            "2027-03-01",
            "2027-04-02",
            "boss",
        )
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
    export = services_portal.generate_export(
        seeded_engine,
        "pe-scoped",
        "acme",
        None,
        "generation",
        "2027-03-01",
        "2027-03-31",
        "2027-04-02",
        "boss",
    )
    assert export["row_count"] == 1
