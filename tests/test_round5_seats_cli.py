"""Round-five workflows enforce seats and answer through the CLI."""

import pytest

from solarline import services_charging, services_community
from solarline.engine import Engine
from solarline.errors import PermissionDeniedError
from tests import conftest as makers
from tests.conftest import RunCli, make_staff_member, seed_cli


def _viewer(engine: Engine) -> None:
    make_staff_member(engine, "vera", "Vera", "viewer")


def test_viewer_cannot_admit_member(seeded_engine: Engine) -> None:
    _viewer(seeded_engine)
    makers.make_energy_community(seeded_engine)
    makers.make_community_member(seeded_engine)
    with pytest.raises(PermissionDeniedError):
        services_community.admit_member(seeded_engine, "member1", "vera")
    row = seeded_engine.show("community_member", "member1", "vera")
    assert row["state"] == "applicant"


def test_viewer_cannot_complete_session(seeded_engine: Engine) -> None:
    _viewer(seeded_engine)
    makers.make_charge_point(seeded_engine)
    makers.make_charging_session(seeded_engine)
    with pytest.raises(PermissionDeniedError):
        services_charging.complete_session(seeded_engine, "sess1", "ctariff1", "vera")


def test_viewer_cannot_pay_member_bill(seeded_engine: Engine) -> None:
    _viewer(seeded_engine)
    with pytest.raises(PermissionDeniedError):
        services_community.pay_member_bill(seeded_engine, "mbill1", "2027-04-12", "vera")


def test_community_cli_journey(run_cli: RunCli) -> None:
    seed_cli(run_cli)
    code, out, _ = run_cli(
        "energy_community",
        "create",
        "comm1",
        "--name",
        "Riverside",
        "--region",
        "south",
        "--legal-form",
        "cooperative",
        "--capacity-w",
        "250000",
        "--share-price-cents",
        "250.00",
        "--founded-on",
        "2026-06-01",
    )
    assert code == 0, out
    code, _, err = run_cli("activate-community", "comm1")
    assert code == 1
    assert "community_without_members" in err
    code, out, _ = run_cli("report", "communities", "--as-of", "2027-04-20")
    assert code == 0
    assert "comm1" in out


def test_charging_cli_refusal_exit_codes(run_cli: RunCli) -> None:
    seed_cli(run_cli)
    code, _, err = run_cli("fault-charge-point", "missing")
    assert code == 1
    assert "not_found" in err or "missing" in err
    code, _, err = run_cli("report", "charging", "--as-of", "not-a-date")
    assert code == 2
    assert "bad_date" in err
