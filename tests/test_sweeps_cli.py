"""Sweep commands through the CLI entry point."""

from tests.conftest import RunCli, bootstrap_cli


def test_sweep_commands_run(run_cli: RunCli) -> None:
    bootstrap_cli(run_cli)
    for command in (
        "escalate-overdue-activities",
        "expire-tariff-plans",
        "flag-components-past-life",
    ):
        code, _, err = run_cli(command, "--as-of", "2027-06-01")
        assert code == 0, err
    code, out, err = run_cli(
        "nurture-stale-leads", "--as-of", "2027-06-01", "--stale-days", "14"
    )
    assert code == 0, err
    assert "nurtured=0" in out


def test_sweep_bad_date_refused(run_cli: RunCli) -> None:
    bootstrap_cli(run_cli)
    code, _, err = run_cli("expire-tariff-plans", "--as-of", "soon")
    assert code == 2
    assert "bad_date" in err
