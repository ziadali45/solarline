"""Audit commands through the real CLI entry point."""

import json

from tests.conftest import RunCli, cli_create_attempt, seed_cli


def test_audit_cli_round_trip(run_cli: RunCli) -> None:
    seed_cli(run_cli)
    code, _, err = cli_create_attempt(run_cli, "compliance_obligation", "obl1")
    assert code == 0, err
    code, out, err = run_cli("--json", "review-obligation", "obl1", "--reviewed-on", "2027-12-01")
    assert code == 0, err
    assert json.loads(out)["review_on"] == "2028-11-30"
    code, out, err = run_cli("--json", "report", "audit", "--as-of", "2027-12-15")
    assert code == 0, err
    assert json.loads(out)["obligations_due"] == []


def test_audit_cli_finding_flow(run_cli: RunCli) -> None:
    seed_cli(run_cli)
    code, _, err = cli_create_attempt(run_cli, "audit_programme", "aud1")
    assert code == 0, err
    code, _, err = cli_create_attempt(run_cli, "audit_finding", "find1")
    assert code == 0, err
    code, out, err = run_cli("--json", "report", "diary", "--as-of", "2027-09-15")
    assert code == 0, err
    entities = {item["entity"] for item in json.loads(out)["items"]}
    assert "audit_finding" in entities
