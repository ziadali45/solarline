"""Telemetry operations book, checks and CLI assert outcomes."""

import json

from solarline import checks, reports, services_telemetryops
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    RunCli,
    assert_duplicate,
    bootstrap_cli,
    cli_seed_record,
    cli_site,
    make_alarm_threshold,
    make_data_logger,
    make_scada_point,
    make_telemetry_gap,
)


def _seed_telemetryops(engine: Engine) -> None:
    make_data_logger(engine, "r8telemetryops1")
    services_telemetryops.activate_data_logger(engine, "r8telemetryops1", "boss")
    make_alarm_threshold(engine, "r8telemetryops2")
    services_telemetryops.activate_alarm_threshold(engine, "r8telemetryops2", "boss")
    make_telemetry_gap(engine, "r8telemetryops3")
    engine.transition("telemetry_gap", "r8telemetryops3", "backfilled", "boss")
    services_telemetryops.accept_telemetry_gap(engine, "r8telemetryops3", "boss")
    make_scada_point(engine, "r8telemetryops4")
    services_telemetryops.activate_scada_point(engine, "r8telemetryops4", "boss")


def test_telemetryops_book_values(seeded_engine: Engine, store: Store) -> None:
    _seed_telemetryops(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "telemetryops", "2027-12-31")
    assert book["loggers_active"] == 1
    assert book["thresholds_active"] == 1
    assert book["gap_minutes_accepted"] == 95
    assert book["scada_points_active"] == 1


def test_telemetryops_checks_clean_then_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_telemetryops(seeded_engine)
    result = checks.run_checks(store, "2027-12-31")
    failing = {c["check"] for c in result["checks"] if c["status"] == "fail"}
    assert "active_logger_channels_over" not in failing
    assert "active_threshold_unordered" not in failing
    assert "accepted_gap_not_backfilled" not in failing
    assert "active_scada_point_invalid" not in failing
    store.execute("UPDATE data_logger SET channels_used = 40 WHERE id = 'r8telemetryops1'")
    result = checks.run_checks(store, "2027-12-31")
    failing = {c["check"] for c in result["checks"] if c["status"] == "fail"}
    assert "active_logger_channels_over" in failing


def test_telemetryops_duplicate_refused(seeded_engine: Engine) -> None:
    assert_duplicate(seeded_engine, make_data_logger, "r8telemetryops1", "data_logger")
    assert_duplicate(seeded_engine, make_alarm_threshold, "r8telemetryops2", "alarm_threshold")
    assert_duplicate(seeded_engine, make_telemetry_gap, "r8telemetryops3", "telemetry_gap")
    assert_duplicate(seeded_engine, make_scada_point, "r8telemetryops4", "scada_point")


def test_telemetryops_cli_report(run_cli: RunCli) -> None:
    bootstrap_cli(run_cli)
    cli_site(run_cli)
    cli_seed_record(run_cli, "data_logger", "r8telemetryops1")
    cli_seed_record(run_cli, "alarm_threshold", "r8telemetryops2")
    cli_seed_record(run_cli, "telemetry_gap", "r8telemetryops3")
    cli_seed_record(run_cli, "scada_point", "r8telemetryops4")
    code, out, err = run_cli("--json", "report", "telemetryops", "--as-of", "2027-12-31")
    assert code == 0, err
    book = json.loads(out)
    assert "loggers_active" in book
    assert "thresholds_active" in book
    assert "gap_minutes_accepted" in book
    assert "scada_points_active" in book
