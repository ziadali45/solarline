"""Ecology enhancements book, checks and CLI assert outcomes."""

from solarline import reports, services_ecology
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    RunCli,
    assert_book_cli,
    assert_checks_clean,
    assert_duplicate,
    failing_checks,
    make_bat_box,
    make_hedgerow_planting,
    make_pond_creation,
    make_wildflower_strip,
)


def _seed_ecology(engine: Engine) -> None:
    make_hedgerow_planting(engine, "r8ecology1")
    engine.transition("hedgerow_planting", "r8ecology1", "planted", "boss")
    services_ecology.establish_hedgerow(engine, "r8ecology1", "boss")
    make_pond_creation(engine, "r8ecology2")
    engine.transition("pond_creation", "r8ecology2", "dug", "boss")
    services_ecology.fill_pond(engine, "r8ecology2", "boss")
    make_bat_box(engine, "r8ecology3")
    services_ecology.inspect_bat_box(engine, "r8ecology3", "boss")
    make_wildflower_strip(engine, "r8ecology4")
    engine.transition("wildflower_strip", "r8ecology4", "germinated", "boss")
    services_ecology.confirm_wildflower(engine, "r8ecology4", "boss")


def test_ecology_book_values(seeded_engine: Engine, store: Store) -> None:
    _seed_ecology(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "ecology", "2027-12-31")
    assert book["hedgerow_length_m"] == 420
    assert book["pond_area_m2"] == 380
    assert book["bat_boxes_installed"] == 1
    assert book["wildflower_area_m2"] == 2400


def test_ecology_checks_clean_then_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_ecology(seeded_engine)
    assert_checks_clean(
        store,
        (
            "established_hedgerow_survival_low",
            "filled_pond_too_shallow",
            "inspected_bat_box_low",
            "flowering_wildflower_species_low",
        ),
    )
    store.execute("UPDATE hedgerow_planting SET survival_bp = 4000 WHERE id = 'r8ecology1'")
    assert "established_hedgerow_survival_low" in failing_checks(store)


def test_ecology_duplicate_refused(seeded_engine: Engine) -> None:
    assert_duplicate(seeded_engine, make_hedgerow_planting, "r8ecology1", "hedgerow_planting")
    assert_duplicate(seeded_engine, make_pond_creation, "r8ecology2", "pond_creation")
    assert_duplicate(seeded_engine, make_bat_box, "r8ecology3", "bat_box")
    assert_duplicate(seeded_engine, make_wildflower_strip, "r8ecology4", "wildflower_strip")


def test_ecology_cli_report(run_cli: RunCli) -> None:
    assert_book_cli(
        run_cli,
        "ecology",
        ("hedgerow_planting", "pond_creation", "bat_box", "wildflower_strip"),
        ("hedgerow_length_m", "pond_area_m2", "bat_boxes_installed", "wildflower_area_m2"),
    )
