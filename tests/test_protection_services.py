"""Protection workflows: measured verdicts and PPE bands."""

import pytest

from solarline import errors, services_protection
from solarline.engine import Engine
from tests.conftest import (
    make_arc_flash_study,
    make_earthing_test,
    make_lightning_protection,
    make_surge_device,
)


def test_earthing_verdict_bands() -> None:
    assert services_protection.earthing_verdict(820, 1000) == "pass"
    assert services_protection.earthing_verdict(950, 1000) == "marginal"
    assert services_protection.earthing_verdict(1001, 1000) == "fail"


def test_ppe_category_bands() -> None:
    assert services_protection.ppe_category(400) == "cat1"
    assert services_protection.ppe_category(640) == "cat2"
    assert services_protection.ppe_category(2500) == "cat3"
    assert services_protection.ppe_category(2501) == "cat4"


def test_verify_earthing_and_issue_arc_flash(seeded_engine: Engine) -> None:
    make_earthing_test(seeded_engine, resistance_milliohm="1200")
    seeded_engine.transition("earthing_test", "earth1", "recorded", "boss")
    with pytest.raises(errors.RefusalError) as caught:
        services_protection.verify_earthing_test(seeded_engine, "earth1", "boss")
    assert caught.value.code == "earthing_verdict_mismatch"
    make_earthing_test(seeded_engine, "earth2", tested_on="2027-06-11")
    seeded_engine.transition("earthing_test", "earth2", "recorded", "boss")
    assert services_protection.verify_earthing_test(seeded_engine, "earth2", "boss")["state"] == (
        "verified"
    )
    make_arc_flash_study(seeded_engine)
    seeded_engine.transition("arc_flash_study", "arc1", "in_progress", "boss")
    assert services_protection.issue_arc_flash_study(seeded_engine, "arc1", "boss")["state"] == (
        "issued"
    )


def test_inspect_lightning_and_replace_surge(seeded_engine: Engine) -> None:
    make_lightning_protection(seeded_engine)
    seeded_engine.transition("lightning_protection", "lp1", "installed", "boss")
    inspected = services_protection.inspect_lightning_protection(
        seeded_engine, "lp1", "2028-05-20", 365, "boss"
    )
    assert inspected["state"] == "inspected"
    assert inspected["inspection_due_on"] == "2029-05-20"
    make_surge_device(seeded_engine)
    seeded_engine.transition("surge_device", "spd1", "degraded", "boss")
    replaced = services_protection.replace_surge_device(seeded_engine, "spd1", "boss")
    assert replaced["state"] == "replaced"
