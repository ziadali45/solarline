"""Round-five CLI refusals carry exit codes and stable error names."""

import pytest

from tests.conftest import RunCli, seed_cli


@pytest.mark.parametrize(
    "argv",
    [
        ("activate-community", "missing"),
        ("admit-member", "missing"),
        ("settle-period", "missing"),
        ("activate-charge-point", "missing"),
        ("fault-charge-point", "missing"),
        ("restore-charge-point", "missing"),
        ("bill-session", "missing"),
        ("activate-charging-tariff", "missing"),
    ],
)
def test_missing_round5_records_exit_one(run_cli: RunCli, argv: tuple[str, ...]) -> None:
    seed_cli(run_cli)
    code, _, err = run_cli(*argv)
    assert code == 1
    assert "missing" in err


@pytest.mark.parametrize(
    "argv",
    [
        ("overdue-member-bills", "--as-of", "not-a-date"),
        ("expire-charging-tariffs", "--as-of", "2027-13-01"),
        ("flag-stale-sessions", "--as-of", "tomorrow"),
        ("report", "allocations", "--as-of", "20/04/2027"),
        ("report", "roaming", "--as-of", ""),
    ],
)
def test_bad_round5_dates_exit_two(run_cli: RunCli, argv: tuple[str, ...]) -> None:
    seed_cli(run_cli)
    code, _, err = run_cli(*argv)
    assert code == 2
    assert "bad_date" in err


def test_sweeps_on_empty_database_answer_zero(run_cli: RunCli) -> None:
    seed_cli(run_cli)
    for command in (
        "overdue-member-bills",
        "expire-charging-tariffs",
        "flag-stale-sessions",
    ):
        code, out, _ = run_cli(command, "--as-of", "2027-04-20")
        assert code == 0, out
        assert "0" in out
