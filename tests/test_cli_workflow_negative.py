"""Workflow commands refuse missing records with exit 1."""

from tests.conftest import RunCli, bootstrap_cli


def test_workflow_commands_missing_records(run_cli: RunCli) -> None:
    bootstrap_cli(run_cli)
    cases = [
        ("accept-renewal", "missing"),
        ("apply-sla-credit", "missing"),
        ("close-incident", "missing"),
        (
            "receive-goods",
            "missing",
            "gr1",
            "--received-on",
            "2027-02-20",
            "--units-received",
            "1",
        ),
    ]
    for argv in cases:
        code, _, err = run_cli(*argv)
        assert code == 1, argv
        assert "not_found" in err, argv


def test_expire_training_bad_date(run_cli: RunCli) -> None:
    bootstrap_cli(run_cli)
    code, _, err = run_cli("expire-training", "--as-of", "not-a-date")
    assert code == 2
    assert err
