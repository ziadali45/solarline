"""Training academy workflow gates assert outcomes."""

from solarline import services_academy
from solarline.engine import Engine
from tests.conftest import (
    assert_gate,
    make_apprenticeship_record,
    make_certification_renewal,
    make_competency_assessment,
    make_safety_drill,
)


def test_pass_competency_gate(seeded_engine: Engine) -> None:
    assert_gate(
        seeded_engine,
        make_competency_assessment,
        services_academy.pass_competency,
        "competency_assessment",
        "r8academy1bad",
        "r8academy1",
        "competency_below_pass",
        "passed",
        path=("assessed",),
        bad={"score_bp": "5000"},
        good={"skill": "dc_isolation-2"},
    )


def test_complete_apprenticeship_gate(seeded_engine: Engine) -> None:
    assert_gate(
        seeded_engine,
        make_apprenticeship_record,
        services_academy.complete_apprenticeship,
        "apprenticeship_record",
        "r8academy2bad",
        "r8academy2",
        "apprenticeship_hours_short",
        "completed",
        path=("in_progress",),
        bad={"hours_logged": "900"},
        good={"programme": "electrical_l3-2"},
    )


def test_renew_certification_gate(seeded_engine: Engine) -> None:
    assert_gate(
        seeded_engine,
        make_certification_renewal,
        services_academy.renew_certification,
        "certification_renewal",
        "r8academy3bad",
        "r8academy3",
        "certification_not_extended",
        "renewed",
        path=(),
        bad={"new_expires_on": "2027-01-01"},
        good={"certification": "working_at_height-2"},
    )


def test_close_safety_drill_gate(seeded_engine: Engine) -> None:
    assert_gate(
        seeded_engine,
        make_safety_drill,
        services_academy.close_safety_drill,
        "safety_drill",
        "r8academy4bad",
        "r8academy4",
        "drill_over_limit",
        "closed",
        path=("performed",),
        bad={"evacuation_seconds": "420"},
        good={"kind": "rescue"},
    )
