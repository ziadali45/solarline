"""Survey and yield-estimate records through the engine."""

import pytest

from solarline.engine import Engine
from solarline.errors import InputError, RefusalError
from tests.conftest import make_admin, make_customer, make_site, make_survey
from solarline.yield_math import annual_yield_wh


def seeded(engine: Engine) -> None:
    make_admin(engine)
    make_customer(engine)
    make_site(engine)


def test_survey_lifecycle(engine: Engine) -> None:
    seeded(engine)
    make_survey(engine)
    assert engine.transition("survey", "sv1", "complete", "boss")["state"] == "complete"
    assert engine.transition("survey", "sv1", "approved", "boss")["state"] == "approved"
    with pytest.raises(RefusalError):
        engine.transition("survey", "sv1", "draft", "boss")


def test_survey_bad_date_and_pitch_refused(engine: Engine) -> None:
    seeded(engine)
    base = {
        "site_id": "site1",
        "surveyor_id": "boss",
        "surveyed_on": "2026-02-30",
        "roof_pitch_deg": "30",
        "azimuth_deg": "180",
        "shading_loss_bp": "0",
        "structure": "sound",
    }
    with pytest.raises(InputError) as caught:
        engine.create("survey", "svx", base, "boss")
    assert caught.value.code == "bad_date"
    base["surveyed_on"] = "2026-12-20"
    base["roof_pitch_deg"] = "91"
    with pytest.raises(InputError):
        engine.create("survey", "svx", base, "boss")


def test_yield_estimate_stores_computed_figure(engine: Engine) -> None:
    seeded(engine)
    make_survey(engine)
    computed = annual_yield_wh(10000, 1500, 1000, 1400)
    row = engine.create(
        "yield_estimate",
        "ye1",
        {
            "site_id": "site1",
            "survey_id": "sv1",
            "capacity_w": "10000",
            "specific_yield_wh_per_w": "1500",
            "system_loss_bp": "1400",
            "annual_yield_wh": str(computed),
            "confidence_bp": "9000",
        },
        "boss",
    )
    assert row["annual_yield_wh"] == 11_610_000
    assert engine.transition("yield_estimate", "ye1", "issued", "boss")["state"] == "issued"
