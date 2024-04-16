"""Round-four workflows enforce their seats once registry locks."""

import pytest

from solarline import services_crm, services_sweeps, services_tariff
from solarline.engine import Engine
from solarline.errors import PermissionDeniedError
from tests import conftest as makers
from tests.conftest import make_staff_member


def _viewer(engine: Engine) -> None:
    make_staff_member(engine, "vera", "Vera", "viewer")


def test_viewer_cannot_qualify_lead(seeded_engine: Engine) -> None:
    _viewer(seeded_engine)
    makers.make_lead(seeded_engine)
    with pytest.raises(PermissionDeniedError):
        services_crm.qualify_lead(seeded_engine, "lead1", 5000, "vera")


def test_viewer_cannot_activate_plan(seeded_engine: Engine) -> None:
    _viewer(seeded_engine)
    makers.make_tariff_plan(seeded_engine)
    with pytest.raises(PermissionDeniedError):
        services_tariff.activate_plan(seeded_engine, "plan1", "vera")


def test_viewer_cannot_run_sweeps(seeded_engine: Engine) -> None:
    _viewer(seeded_engine)
    with pytest.raises(PermissionDeniedError):
        services_sweeps.expire_tariff_plans(seeded_engine, "2027-06-01", "vera")
    with pytest.raises(PermissionDeniedError):
        services_sweeps.flag_components_past_life(seeded_engine, "2027-06-01", "vera")


def test_commercial_write_seat_but_not_manage(
    seeded_engine: Engine,
) -> None:
    make_staff_member(seeded_engine, "cora", "Cora", "commercial")
    makers.make_lead(seeded_engine, actor="cora")
    row = seeded_engine.show("lead", "lead1", "cora")
    assert row["state"] == "new"
    with pytest.raises(PermissionDeniedError):
        services_crm.qualify_lead(seeded_engine, "lead1", 5000, "cora")
    makers.make_tariff_plan(seeded_engine)
    makers.make_optimisation_run(seeded_engine)
    with pytest.raises(PermissionDeniedError):
        services_tariff.issue_run(seeded_engine, "opt1", "cora")
