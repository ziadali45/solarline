"""Carbon accounting workflow gates assert outcomes."""

from solarline import services_carbon
from solarline.engine import Engine
from tests.conftest import (
    assert_gate,
    make_avoided_emissions_statement,
    make_carbon_inventory,
    make_embodied_carbon_record,
    make_offset_retirement,
)


def test_verify_carbon_inventory_gate(seeded_engine: Engine) -> None:
    assert_gate(
        seeded_engine,
        make_carbon_inventory,
        services_carbon.verify_carbon_inventory,
        "carbon_inventory",
        "r8carbon1bad",
        "r8carbon1",
        "carbon_inventory_empty",
        "verified",
        path=(),
        bad={"scope1_kg": "0", "scope2_kg": "0", "scope3_kg": "0"},
        good={"year": "2028"},
    )


def test_accept_embodied_carbon_gate(seeded_engine: Engine) -> None:
    assert_gate(
        seeded_engine,
        make_embodied_carbon_record,
        services_carbon.accept_embodied_carbon,
        "embodied_carbon_record",
        "r8carbon2bad",
        "r8carbon2",
        "embodied_carbon_mismatch",
        "accepted",
        path=("checked",),
        bad={"declared_total_kg": "1000"},
        good={"batch_ref": "MOD-2027-A-2"},
    )


def test_retire_offset_gate(seeded_engine: Engine) -> None:
    assert_gate(
        seeded_engine,
        make_offset_retirement,
        services_carbon.retire_offset,
        "offset_retirement",
        "r8carbon3bad",
        "r8carbon3",
        "offset_tonnes_invalid",
        "retired",
        path=(),
        bad={"tonnes": "0"},
        good={"registry_ref": "OFF-991-2"},
    )


def test_issue_avoided_statement_gate(seeded_engine: Engine) -> None:
    assert_gate(
        seeded_engine,
        make_avoided_emissions_statement,
        services_carbon.issue_avoided_statement,
        "avoided_emissions_statement",
        "r8carbon4bad",
        "r8carbon4",
        "avoided_emissions_mismatch",
        "issued",
        path=(),
        bad={"avoided_kg": "1000"},
        good={"period_start": "2027-08-15"},
    )
