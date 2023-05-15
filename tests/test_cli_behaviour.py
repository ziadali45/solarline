"""CLI behaviour: text and JSON answers, exit codes, error shape."""

import json
from collections.abc import Callable

RunCli = Callable[..., tuple[int, str, str]]


def bootstrap(run_cli: RunCli) -> None:
    code, _, _ = run_cli(
        "staff",
        "create",
        "boss",
        "--full-name",
        "Boss",
        "--role",
        "admin",
        "--email",
        "boss@example.com",
    )
    assert code == 0
    code, _, _ = run_cli(
        "customer",
        "create",
        "acme",
        "--name",
        "Acme",
        "--kind",
        "commercial",
        "--email",
        "ops@acme.example",
        "--credit-limit-cents",
        "50000.00",
    )
    assert code == 0


def test_json_show_and_list(run_cli: RunCli) -> None:
    bootstrap(run_cli)
    code, out, _ = run_cli("--json", "customer", "show", "acme")
    assert code == 0
    payload = json.loads(out)
    assert payload["id"] == "acme"
    assert payload["credit_limit_cents"] == 5000000
    code, out, _ = run_cli("--json", "customer", "list")
    assert code == 0
    assert [row["id"] for row in json.loads(out)] == ["acme"]


def test_text_output_is_key_value(run_cli: RunCli) -> None:
    bootstrap(run_cli)
    code, out, _ = run_cli("customer", "show", "acme")
    assert code == 0
    assert "id=acme" in out
    assert "state=prospect" in out


def test_unknown_record_exit_1(run_cli: RunCli) -> None:
    bootstrap(run_cli)
    code, _, err = run_cli("customer", "show", "nope")
    assert code == 1
    assert "not_found" in err


def test_bad_value_exit_2(run_cli: RunCli) -> None:
    bootstrap(run_cli)
    code, _, err = run_cli(
        "customer",
        "create",
        "bad",
        "--name",
        "Bad",
        "--kind",
        "bogus",
        "--email",
        "b@example.com",
        "--credit-limit-cents",
        "0",
    )
    assert code == 2
    assert "bad_value" in err


def test_health_and_diagnose_json(run_cli: RunCli) -> None:
    bootstrap(run_cli)
    code, out, _ = run_cli("--json", "health")
    assert code == 0
    assert json.loads(out)["status"] == "ok"
    code, out, _ = run_cli("--json", "diagnose", "--as-of", "2027-02-01")
    assert code == 0
    payload = json.loads(out)
    assert payload["integrity"]["integrity_ok"] is True
    assert payload["schema"]["up_to_date"] is True


def test_report_and_search_commands(run_cli: RunCli) -> None:
    bootstrap(run_cli)
    code, out, _ = run_cli("--json", "report", "pipeline")
    assert code == 0
    assert json.loads(out)["customer"] == {"prospect": 1}
    code, out, _ = run_cli("--json", "search", "Acme")
    assert code == 0
    hits = json.loads(out)["hits"]
    assert any(hit["id"] == "acme" for hit in hits)


def test_check_clean_exit_0(run_cli: RunCli) -> None:
    bootstrap(run_cli)
    code, out, _ = run_cli("--json", "check", "--as-of", "2027-02-01")
    assert code == 0
    assert json.loads(out)["failures"] == 0


def test_audit_command(run_cli: RunCli) -> None:
    bootstrap(run_cli)
    code, out, _ = run_cli("--json", "audit", "--entity", "customer", "--record", "acme")
    assert code == 0
    rows = json.loads(out)
    assert rows[0]["action"] == "create"
    assert rows[0]["actor"] == "boss"
