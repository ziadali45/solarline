"""Import/export round trip and partial-failure reporting."""

import json
from pathlib import Path

from tests.conftest import RunCli, as_json, cli_customer, cli_staff


def test_export_import_round_trip(run_cli: RunCli, tmp_path: Path) -> None:
    assert run_cli("init")[0] == 0
    cli_staff(run_cli, "boss", "Boss", "admin")
    cli_customer(run_cli, credit="10.00")
    path = str(tmp_path / "customers.json")
    code, out, _ = run_cli("--json", "export", "customer", path)
    assert code == 0
    assert as_json(out)["count"] == 1  # type: ignore[index]
    payload = json.loads(Path(path).read_text())
    payload["records"][0]["id"] = "acme-copy"
    payload["records"][0]["email"] = "copy@acme.example"
    Path(path).write_text(json.dumps(payload))
    code, out, _ = run_cli("--json", "import", "customer", path)
    assert code == 0
    result = as_json(out)
    assert result["imported"] == ["acme-copy"]  # type: ignore[index]
    code, out, _ = run_cli("--json", "customer", "show", "acme-copy")
    row = as_json(out)
    assert row["credit_limit_cents"] == 1000  # type: ignore[index]


def test_import_partial_failure_exit_1(run_cli: RunCli, tmp_path: Path) -> None:
    assert run_cli("init")[0] == 0
    cli_staff(run_cli, "boss", "Boss", "admin")
    cli_customer(run_cli, credit="10.00")
    path = tmp_path / "mixed.json"
    path.write_text(
        json.dumps(
            {
                "records": [
                    {
                        "id": "good",
                        "name": "Good",
                        "kind": "residential",
                        "email": "g@example.com",
                        "credit_limit_cents": 0,
                    },
                    {
                        "id": "bad",
                        "name": "Bad",
                        "kind": "castle",
                        "email": "b@example.com",
                        "credit_limit_cents": 0,
                    },
                ]
            }
        )
    )
    code, out, _ = run_cli("--json", "import", "customer", str(path))
    assert code == 1
    result = as_json(out)
    assert result["imported"] == ["good"]  # type: ignore[index]
    failures = result["failures"]  # type: ignore[index]
    assert failures[0]["id"] == "bad"
    assert failures[0]["code"] == "schema_violation"
