"""Carbon accounting workflow gates assert outcomes."""

import pytest

from solarline import errors, services_carbon
from solarline.engine import Engine
from tests.conftest import (
    make_avoided_emissions_statement,
    make_carbon_inventory,
    make_embodied_carbon_record,
    make_offset_retirement,
)


def test_verify_carbon_inventory_gate(seeded_engine: Engine) -> None:
    make_carbon_inventory(
        seeded_engine, "r8carbon1bad", scope1_kg="0", scope2_kg="0", scope3_kg="0"
    )
    with pytest.raises(errors.RefusalError) as caught:
        services_carbon.verify_carbon_inventory(seeded_engine, "r8carbon1bad", "boss")
    assert caught.value.code == "carbon_inventory_empty"
    make_carbon_inventory(seeded_engine, "r8carbon1", year="2028")
    done = services_carbon.verify_carbon_inventory(seeded_engine, "r8carbon1", "boss")
    assert done["state"] == "verified"


def test_accept_embodied_carbon_gate(seeded_engine: Engine) -> None:
    make_embodied_carbon_record(seeded_engine, "r8carbon2bad", declared_total_kg="1000")
    seeded_engine.transition("embodied_carbon_record", "r8carbon2bad", "checked", "boss")
    with pytest.raises(errors.RefusalError) as caught:
        services_carbon.accept_embodied_carbon(seeded_engine, "r8carbon2bad", "boss")
    assert caught.value.code == "embodied_carbon_mismatch"
    make_embodied_carbon_record(seeded_engine, "r8carbon2", batch_ref="MOD-2027-A-2")
    seeded_engine.transition("embodied_carbon_record", "r8carbon2", "checked", "boss")
    done = services_carbon.accept_embodied_carbon(seeded_engine, "r8carbon2", "boss")
    assert done["state"] == "accepted"


def test_retire_offset_gate(seeded_engine: Engine) -> None:
    make_offset_retirement(seeded_engine, "r8carbon3bad", tonnes="0")
    with pytest.raises(errors.RefusalError) as caught:
        services_carbon.retire_offset(seeded_engine, "r8carbon3bad", "boss")
    assert caught.value.code == "offset_tonnes_invalid"
    make_offset_retirement(seeded_engine, "r8carbon3", registry_ref="OFF-991-2")
    done = services_carbon.retire_offset(seeded_engine, "r8carbon3", "boss")
    assert done["state"] == "retired"


def test_issue_avoided_statement_gate(seeded_engine: Engine) -> None:
    make_avoided_emissions_statement(seeded_engine, "r8carbon4bad", avoided_kg="1000")
    with pytest.raises(errors.RefusalError) as caught:
        services_carbon.issue_avoided_statement(seeded_engine, "r8carbon4bad", "boss")
    assert caught.value.code == "avoided_emissions_mismatch"
    make_avoided_emissions_statement(seeded_engine, "r8carbon4", period_start="2027-08-15")
    done = services_carbon.issue_avoided_statement(seeded_engine, "r8carbon4", "boss")
    assert done["state"] == "issued"
