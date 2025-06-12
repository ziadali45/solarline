"""Quality books, checks, invariants and CLI assert outcomes."""

import json

import pytest

from solarline import checks, errors, reports, services_quality
from solarline.engine import Engine
from solarline.store import Store
from tests import conftest as makers
from tests.conftest import RunCli, cli_create_attempt, seed_cli


def _seed_quality(engine: Engine) -> None:
    makers.make_tool_asset(engine)
    makers.make_calibration_certificate(engine)
    makers.make_lab_test(engine)
    engine.transition("lab_test", "lab1", "received", "boss")
    services_quality.report_lab_test(engine, "lab1", "boss")
    makers.make_structural_assessment(engine)
    engine.transition("structural_assessment", "struct1", "in_progress", "boss")
    services_quality.issue_structural(engine, "struct1", "boss")


def test_calibration_book_lapsed_tools(seeded_engine: Engine, store: Store) -> None:
    _seed_quality(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "calibration", "2028-06-01")
    assert book["certificates_issued"] == 1
    assert [row["id"] for row in book["calibration_lapsed"]] == ["tool1"]
    assert book["by_category"][0]["available"] == 1


def test_quality_book_verdicts(seeded_engine: Engine, store: Store) -> None:
    _seed_quality(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "quality", "2027-06-01")
    assert book["lab_pass_bp"] == 10_000
    assert book["lab_by_kind"][0]["passed"] == 1
    assert book["structures"][0]["issued"] == 1
    assert book["structures"][0]["thinnest_reserve_bp"] == 1800
    assert book["pending_lab_tests"] == []


def test_quality_checks_catch_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_quality(seeded_engine)
    store.execute("UPDATE structural_assessment SET verdict = 'fail' WHERE id = 'struct1'")
    result = checks.run_checks(store, "2028-06-01")
    failing = {c["check"] for c in result["checks"] if c["status"] == "fail"}
    assert "issued_structural_failed_verdict" in failing


def test_quality_invariants_refuse_duplicates(seeded_engine: Engine) -> None:
    makers.make_tool_asset(seeded_engine)
    with pytest.raises(errors.RefusalError) as caught:
        makers.make_tool_asset(seeded_engine, "tool2")
    assert caught.value.code == "duplicate_tool_serial"
    makers.make_lab_test(seeded_engine)
    with pytest.raises(errors.RefusalError) as caught:
        makers.make_lab_test(seeded_engine, "lab2")
    assert caught.value.code == "duplicate_lab_sample"


def test_quality_cli_round_trip(run_cli: RunCli) -> None:
    seed_cli(run_cli)
    code, _, err = cli_create_attempt(run_cli, "tool_asset", "tool1")
    assert code == 0, err
    code, out, err = run_cli(
        "--json", "checkout-tool", "tool1", "--location", "site1", "--as-of", "2027-06-01"
    )
    assert code == 0, err
    assert json.loads(out)["state"] == "checked_out"
    code, out, err = run_cli("--json", "report", "calibration", "--as-of", "2027-06-01")
    assert code == 0, err
    assert json.loads(out)["by_category"][0]["checked_out"] == 1
