"""Water book, checks and invariants assert outcomes."""

import pytest

from solarline import checks, errors, reports, services_water
from solarline.engine import Engine
from solarline.store import Store
from tests import conftest as makers


def _seed_water(engine: Engine) -> None:
    makers.make_flood_risk_assessment(engine)
    engine.transition("flood_risk_assessment", "flood1", "in_progress", "boss")
    services_water.issue_flood_assessment(engine, "flood1", "boss")
    makers.make_drainage_plan(engine)
    services_water.approve_drainage_plan(engine, "drain1", "boss")
    makers.make_watercourse_consent(engine)
    services_water.grant_watercourse_consent(engine, "wc1", "boss")
    makers.make_silt_control(engine)
    makers.make_water_quality_sample(engine)
    engine.transition("water_quality_sample", "wq1", "analysed", "boss")
    services_water.report_water_quality(engine, "wq1", "boss")


def test_water_book_cover_and_currency(seeded_engine: Engine, store: Store) -> None:
    _seed_water(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "water", "2027-11-01")
    assert book["drainage_cover"][0]["required_m3"] == 894
    assert book["drainage_cover"][0]["shortfall_m3"] == 0
    assert book["consents_expiring"] == []
    assert [row["id"] for row in book["silt_inspection_overdue"]] == ["silt1"]
    assert book["flood_assessments_issued"] == 1
    assert book["deepest_peak_depth_mm"] == 180
    assert book["water_quality_pass_bp"] == 10_000


def test_water_checks_catch_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_water(seeded_engine)
    store.execute("UPDATE drainage_plan SET attenuation_m3 = 100 WHERE id = 'drain1'")
    result = checks.run_checks(store, "2027-11-01")
    failing = {c["check"] for c in result["checks"] if c["status"] == "fail"}
    assert "approved_drainage_attenuation_short" in failing
    assert "silt_inspection_overdue" in failing


def test_water_invariants_refuse_duplicates(seeded_engine: Engine) -> None:
    makers.make_drainage_plan(seeded_engine)
    services_water.approve_drainage_plan(seeded_engine, "drain1", "boss")
    with pytest.raises(errors.RefusalError) as caught:
        makers.make_drainage_plan(seeded_engine, "drain2")
    assert caught.value.code == "duplicate_drainage_plan"
    makers.make_watercourse_consent(seeded_engine)
    with pytest.raises(errors.RefusalError) as caught:
        makers.make_watercourse_consent(seeded_engine, "wc2")
    assert caught.value.code == "duplicate_watercourse_consent"
