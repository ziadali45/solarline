"""CLI negative paths: bad actor, bad report, bad dates, seats."""

import json

import pytest

from tests.conftest import RunCli, cli_staff


def test_unknown_report_exit_2(run_cli: RunCli) -> None:
    cli_staff(run_cli, "boss", "Boss", "admin")
    cli_staff(run_cli, "vera", "Vera", "viewer")
    with pytest.raises(SystemExit) as caught:
        run_cli("report", "nope")
    assert caught.value.code == 2


def test_bad_date_exit_2(run_cli: RunCli) -> None:
    cli_staff(run_cli, "boss", "Boss", "admin")
    cli_staff(run_cli, "vera", "Vera", "viewer")
    code, _, err = run_cli("check", "--as-of", "2027-13-01")
    assert code == 2
    assert "bad_date" in err


def test_viewer_write_refused(run_cli: RunCli) -> None:
    cli_staff(run_cli, "boss", "Boss", "admin")
    cli_staff(run_cli, "vera", "Vera", "viewer")
    code, _, err = run_cli(
        "task",
        "create",
        "t1",
        "--title",
        "Nope",
        "--due-on",
        "2027-02-01",
        "--priority",
        "low",
        actor="vera",
    )
    assert code == 1
    assert "permission_denied" in err


def test_viewer_read_allowed(run_cli: RunCli) -> None:
    cli_staff(run_cli, "boss", "Boss", "admin")
    cli_staff(run_cli, "vera", "Vera", "viewer")
    code, out, _ = run_cli("--json", "staff", "list", actor="vera")
    assert code == 0
    assert len(json.loads(out)) == 2


def test_ghost_actor_refused(run_cli: RunCli) -> None:
    cli_staff(run_cli, "boss", "Boss", "admin")
    cli_staff(run_cli, "vera", "Vera", "viewer")
    code, _, err = run_cli("--json", "staff", "list", actor="ghost")
    assert code == 1
    assert "permission_denied" in err


def test_json_error_shape(run_cli: RunCli) -> None:
    cli_staff(run_cli, "boss", "Boss", "admin")
    cli_staff(run_cli, "vera", "Vera", "viewer")
    code, _, err = run_cli("--json", "customer", "show", "nope")
    assert code == 1
    payload = json.loads(err.strip().splitlines()[-1])
    assert payload["error"] == "not_found"
