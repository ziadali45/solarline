"""CLI behaviour: text and JSON answers, exit codes, refusals."""

from collections.abc import Callable

from tests.conftest import as_json

RunCli = Callable[..., tuple[int, str, str]]


def seed(run_cli: RunCli) -> None:
    assert run_cli("init")[0] == 0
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


def test_init_and_health_json(run_cli: RunCli) -> None:
    code, out, _ = run_cli("--json", "init")
    assert code == 0
    payload = as_json(out)
    assert isinstance(payload, dict)
    assert payload["schema_version"] >= 2
    code, out, _ = run_cli("--json", "health")
    assert code == 0
    health = as_json(out)
    assert isinstance(health, dict)
    assert health["status"] == "ok"


def test_customer_round_trip_text_and_json(run_cli: RunCli) -> None:
    seed(run_cli)
    code, out, _ = run_cli(
        "customer",
        "create",
        "acme",
        "--name",
        "Acme",
        "--kind",
        "commercial",
        "--email",
        "a@acme.example",
        "--credit-limit-cents",
        "1234.56",
    )
    assert code == 0
    assert "credit_limit_cents=123456" in out
    code, out, _ = run_cli("--json", "customer", "show", "acme")
    assert code == 0
    row = as_json(out)
    assert isinstance(row, dict)
    assert row["state"] == "prospect"
    assert row["phone"] is None
    code, out, _ = run_cli("customer", "transition", "acme", "--to", "active")
    assert code == 0
    assert "state=active" in out
    code, out, _ = run_cli("--json", "customer", "list", "--state", "active")
    rows = as_json(out)
    assert isinstance(rows, list) and len(rows) == 1


def test_missing_record_exit_1(run_cli: RunCli) -> None:
    seed(run_cli)
    code, _, err = run_cli("customer", "show", "ghost")
    assert code == 1
    assert "not_found" in err


def test_bad_money_exit_2(run_cli: RunCli) -> None:
    seed(run_cli)
    code, _, err = run_cli(
        "customer",
        "create",
        "acme",
        "--name",
        "Acme",
        "--kind",
        "commercial",
        "--email",
        "a@acme.example",
        "--credit-limit-cents",
        "1.005",
    )
    assert code == 2
    assert "bad_value" in err


def test_mutation_without_actor_exit_2(run_cli: RunCli) -> None:
    seed(run_cli)
    code, _, err = run_cli(
        "customer",
        "create",
        "acme",
        "--name",
        "Acme",
        "--kind",
        "commercial",
        "--email",
        "a@acme.example",
        "--credit-limit-cents",
        "0",
        actor=None,
    )
    assert code == 2
    assert "missing_actor" in err


def test_audit_trail_records_mutations(run_cli: RunCli) -> None:
    seed(run_cli)
    run_cli(
        "customer",
        "create",
        "acme",
        "--name",
        "Acme",
        "--kind",
        "commercial",
        "--email",
        "a@acme.example",
        "--credit-limit-cents",
        "0",
    )
    code, out, _ = run_cli("--json", "audit", "--entity", "customer")
    assert code == 0
    rows = as_json(out)
    assert isinstance(rows, list) and rows
    assert rows[0]["action"] == "create"
    assert rows[0]["actor"] == "boss"
