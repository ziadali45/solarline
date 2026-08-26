"""Round-seven registries stay complete and runnable when empty."""

from solarline import checks, reports
from solarline.engine import Engine
from solarline.store import Store


def test_round7_registry_counts(seeded_engine: Engine) -> None:
    assert len(seeded_engine.catalog.names()) == 586
    assert len(reports.REPORTS) == 162
    assert len(checks.CHECKS) == 567


def test_every_report_runs_on_seeded_store(seeded_engine: Engine, store: Store) -> None:
    for name in reports.REPORTS:
        book = reports.run_report(store, seeded_engine.catalog, name, "2027-06-01")
        assert isinstance(book, dict), name


def test_every_check_runs_on_seeded_store(store: Store) -> None:
    result = checks.run_checks(store, "2027-06-01")
    assert len(result["checks"]) == len(checks.CHECKS)
    assert result["failures"] == 0


def test_round7_entities_present(seeded_engine: Engine) -> None:
    names = set(seeded_engine.catalog.names())
    expected = {
        "land_lease",
        "insurance_policy",
        "firmware_release",
        "subcontractor",
        "calibration_certificate",
        "habitat_survey",
        "decommissioning_plan",
        "audit_programme",
        "drone_flight",
        "obsolescence_notice",
        "access_track",
        "flood_risk_assessment",
        "curtailment_instruction",
        "repowering_assessment",
    }
    assert expected <= names


def test_round7_books_present() -> None:
    expected = {
        "land",
        "insurance",
        "firmware",
        "workforce",
        "calibration",
        "environment",
        "eol",
        "audit",
        "drone",
        "obsolescence",
        "access",
        "water",
        "flexibility",
        "repowering",
    }
    assert expected <= set(reports.REPORTS)


def test_entity_fields_do_not_shadow_parser_dests(seeded_engine: Engine) -> None:
    reserved = {"entity_action", "command", "calc_action"}
    for entity in seeded_engine.catalog.entities():
        assert not {field.name for field in entity.fields} & reserved, entity.name
