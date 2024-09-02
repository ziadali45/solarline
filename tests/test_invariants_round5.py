"""Round-five invariants refuse cross-record contradictions at write time."""

import pytest

from solarline import errors
from solarline.engine import Engine
from tests.conftest import (
    make_allocation_period,
    make_charge_point,
    make_charging_session,
    make_community_member,
    make_energy_community,
    make_member_bill,
)


def test_bill_period_community_mismatch_refused(seeded_engine: Engine) -> None:
    make_energy_community(seeded_engine)
    make_energy_community(seeded_engine, "comm2", name="Hilltop Cooperative")
    make_community_member(seeded_engine)
    make_allocation_period(seeded_engine, community_id="comm2")
    with pytest.raises(errors.RefusalError) as caught:
        make_member_bill(seeded_engine)
    assert caught.value.code == "bill_community_mismatch"


def test_duplicate_live_membership_refused(seeded_engine: Engine) -> None:
    make_energy_community(seeded_engine)
    make_community_member(seeded_engine)
    with pytest.raises(errors.RefusalError) as caught:
        make_community_member(seeded_engine, "member2")
    assert caught.value.code == "duplicate_membership"
    seeded_engine.transition("community_member", "member1", "exited", "boss")
    rejoined = make_community_member(seeded_engine, "member2")
    assert rejoined["state"] == "applicant"


def test_charge_point_code_unique_at_site(seeded_engine: Engine) -> None:
    make_charge_point(seeded_engine)
    with pytest.raises(errors.RefusalError) as caught:
        make_charge_point(seeded_engine, "cp2")
    assert caught.value.code == "duplicate_charge_point_code"
    other = make_charge_point(seeded_engine, "cp2", code="CP-02")
    assert other["code"] == "CP-02"


def test_session_completion_needs_energy(seeded_engine: Engine) -> None:
    make_charge_point(seeded_engine)
    make_charging_session(seeded_engine, energy_wh="0")
    with pytest.raises(errors.RefusalError) as caught:
        seeded_engine.transition("charging_session", "sess1", "completed", "boss")
    assert caught.value.code == "session_without_energy"
    assert seeded_engine.show("charging_session", "sess1", "boss")["state"] == "open"


def test_allocation_transition_within_generation(seeded_engine: Engine) -> None:
    make_energy_community(seeded_engine)
    make_allocation_period(seeded_engine, allocated_wh="18000001")
    with pytest.raises(errors.RefusalError) as caught:
        seeded_engine.transition("allocation_period", "alloc1", "allocated", "boss")
    assert caught.value.code == "allocation_exceeds_generation"
    assert seeded_engine.show("allocation_period", "alloc1", "boss")["state"] == "draft"
