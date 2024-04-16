"""JSON answers for round-four commands carry the same figures."""

import json

from tests.conftest import RunCli, bootstrap_cli, cli_create_attempt


def test_json_sweep_answer(run_cli: RunCli) -> None:
    bootstrap_cli(run_cli)
    code, out, err = run_cli("--json", "expire-tariff-plans", "--as-of", "2027-06-01")
    assert code == 0, err
    payload = json.loads(out)
    assert payload["expired"] == 0
    assert payload["as_of"] == "2027-06-01"


def test_json_report_tariffs(run_cli: RunCli) -> None:
    bootstrap_cli(run_cli)
    code, out, err = run_cli("--json", "report", "tariffs", "--as-of", "2027-06-01")
    assert code == 0, err
    payload = json.loads(out)
    assert payload["active_plans"] == []


def test_json_lead_create_and_show(run_cli: RunCli) -> None:
    bootstrap_cli(run_cli)
    code, _, err = cli_create_attempt(run_cli, "lead", "lead1", customer_id="acme")
    assert code == 0, err
    code, out, err = run_cli("--json", "lead", "show", "lead1")
    assert code == 0, err
    payload = json.loads(out)
    assert payload["score_bp"] == 7000
    assert payload["state"] == "new"
