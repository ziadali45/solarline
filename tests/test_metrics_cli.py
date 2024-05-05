"""Metrics command answers in text and JSON."""

import json

from tests.conftest import RunCli, bootstrap_cli


def test_metrics_text(run_cli: RunCli) -> None:
    bootstrap_cli(run_cli)
    code, out, err = run_cli("metrics")
    assert code == 0, err
    assert "solarline_schema_version" in out
    assert "solarline_new_leads 0" in out


def test_metrics_json(run_cli: RunCli) -> None:
    bootstrap_cli(run_cli)
    code, out, err = run_cli("--json", "metrics")
    assert code == 0, err
    payload = json.loads(out)
    assert payload["records_total"] >= 2
    assert payload["open_opportunities"] == 0
