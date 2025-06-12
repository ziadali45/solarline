"""Land workflows: lease, break, review, easement and bond rules."""

import pytest

from solarline import errors, services_land
from solarline.engine import Engine
from tests.conftest import (
    make_easement,
    make_land_lease,
    make_reinstatement_bond,
    make_rent_review,
)


def _live_lease(engine: Engine) -> None:
    make_land_lease(engine)
    services_land.activate_lease(engine, "lease1", "boss")


def test_activate_lease_requires_rent_and_sound_period(seeded_engine: Engine) -> None:
    make_land_lease(seeded_engine, annual_rent_cents="0")
    with pytest.raises(errors.RefusalError) as caught:
        services_land.activate_lease(seeded_engine, "lease1", "boss")
    assert caught.value.code == "lease_rent_missing"
    make_land_lease(seeded_engine, "lease2", parcel_ref="HE-115", ends_on="2026-01-01")
    with pytest.raises(errors.RefusalError) as caught:
        services_land.activate_lease(seeded_engine, "lease2", "boss")
    assert caught.value.code == "lease_period_inverted"
    make_land_lease(seeded_engine, "lease3", parcel_ref="HE-116", break_on="2060-01-01")
    with pytest.raises(errors.RefusalError) as caught:
        services_land.activate_lease(seeded_engine, "lease3", "boss")
    assert caught.value.code == "lease_break_outside_term"
    make_land_lease(seeded_engine, "lease4", parcel_ref="HE-117")
    assert services_land.activate_lease(seeded_engine, "lease4", "boss")["state"] == "active"
    with pytest.raises(errors.RefusalError) as caught:
        services_land.activate_lease(seeded_engine, "lease4", "boss")
    assert caught.value.code == "lease_not_draft"


def test_serve_break_before_break_day_only(seeded_engine: Engine) -> None:
    _live_lease(seeded_engine)
    with pytest.raises(errors.RefusalError) as caught:
        services_land.serve_break(seeded_engine, "lease1", "2042-01-01", "boss")
    assert caught.value.code == "break_notice_late"
    served = services_land.serve_break(seeded_engine, "lease1", "2041-06-01", "boss")
    assert served["state"] == "break_served"
    with pytest.raises(errors.RefusalError) as caught:
        services_land.serve_break(seeded_engine, "lease1", "2041-07-01", "boss")
    assert caught.value.code == "lease_not_active"


def test_serve_break_without_break_day_refused(seeded_engine: Engine) -> None:
    seeded_engine.create(
        "land_lease",
        "lease1",
        {
            "site_id": "site1",
            "landlord": "Hartley Estates",
            "parcel_ref": "HE-114",
            "annual_rent_cents": "12000.00",
            "indexation_bp": "250",
            "starts_on": "2027-01-01",
            "ends_on": "2052-01-01",
        },
        "boss",
    )
    services_land.activate_lease(seeded_engine, "lease1", "boss")
    with pytest.raises(errors.RefusalError) as caught:
        services_land.serve_break(seeded_engine, "lease1", "2030-01-01", "boss")
    assert caught.value.code == "lease_has_no_break"


def test_rent_review_moves_lease_rent_exactly(seeded_engine: Engine) -> None:
    _live_lease(seeded_engine)
    make_rent_review(seeded_engine)
    proposed = services_land.propose_rent_review(seeded_engine, "review1", "boss")
    assert proposed["state"] == "proposed"
    agreed = services_land.agree_rent_review(seeded_engine, "review1", 1_290_000, "boss")
    assert agreed["agreed_rent_cents"] == 1_290_000
    applied = services_land.apply_rent_review(seeded_engine, "review1", "boss")
    assert applied["state"] == "applied"
    lease = seeded_engine.show("land_lease", "lease1", "boss")
    assert lease["annual_rent_cents"] == 1_290_000
    with pytest.raises(errors.RefusalError) as caught:
        services_land.apply_rent_review(seeded_engine, "review1", "boss")
    assert caught.value.code == "review_not_agreed"


def test_rent_review_stale_current_rent_refused(seeded_engine: Engine) -> None:
    _live_lease(seeded_engine)
    make_rent_review(seeded_engine, current_rent_cents="11000.00")
    with pytest.raises(errors.RefusalError) as caught:
        services_land.propose_rent_review(seeded_engine, "review1", "boss")
    assert caught.value.code == "review_rent_stale"
    assert seeded_engine.show("rent_review", "review1", "boss")["state"] == "scheduled"


def test_register_easement_requires_width(seeded_engine: Engine) -> None:
    make_easement(seeded_engine, width_mm="0")
    seeded_engine.transition("easement", "ease1", "granted", "boss")
    with pytest.raises(errors.RefusalError) as caught:
        services_land.register_easement(seeded_engine, "ease1", "boss")
    assert caught.value.code == "easement_width_missing"
    make_easement(seeded_engine, "ease2", beneficiary="WaterCo")
    with pytest.raises(errors.RefusalError) as caught:
        services_land.register_easement(seeded_engine, "ease2", "boss")
    assert caught.value.code == "easement_not_granted"
    seeded_engine.transition("easement", "ease2", "granted", "boss")
    assert services_land.register_easement(seeded_engine, "ease2", "boss")["state"] == (
        "registered"
    )


def test_bond_release_waits_for_lease_end(seeded_engine: Engine) -> None:
    _live_lease(seeded_engine)
    make_reinstatement_bond(seeded_engine)
    assert services_land.activate_bond(seeded_engine, "bond1", "boss")["state"] == "active"
    with pytest.raises(errors.RefusalError) as caught:
        services_land.release_bond(seeded_engine, "bond1", "boss")
    assert caught.value.code == "lease_still_live"
    seeded_engine.transition("land_lease", "lease1", "terminated", "boss")
    assert services_land.release_bond(seeded_engine, "bond1", "boss")["state"] == "released"
    with pytest.raises(errors.RefusalError) as caught:
        services_land.release_bond(seeded_engine, "bond1", "boss")
    assert caught.value.code == "bond_not_active"


def test_activate_bond_requires_amount_and_period(seeded_engine: Engine) -> None:
    make_reinstatement_bond(seeded_engine, amount_cents="0")
    with pytest.raises(errors.RefusalError) as caught:
        services_land.activate_bond(seeded_engine, "bond1", "boss")
    assert caught.value.code == "bond_amount_missing"
    make_reinstatement_bond(seeded_engine, "bond2", expires_on="2026-01-01")
    with pytest.raises(errors.RefusalError) as caught:
        services_land.activate_bond(seeded_engine, "bond2", "boss")
    assert caught.value.code == "bond_period_inverted"
