"""Round-four commands refuse unknown records with typed exits."""

from tests.conftest import RunCli, bootstrap_cli


def test_qualify_unknown_lead_exit(run_cli: RunCli) -> None:
    bootstrap_cli(run_cli)
    code, _, err = run_cli("qualify-lead", "ghost", "--minimum-score-bp", "5000")
    assert code == 1
    assert "not_found" in err


def test_activate_unknown_plan_exit(run_cli: RunCli) -> None:
    bootstrap_cli(run_cli)
    code, _, err = run_cli("activate-plan", "ghost")
    assert code == 1
    assert "not_found" in err


def test_complete_unknown_transfer_exit(run_cli: RunCli) -> None:
    bootstrap_cli(run_cli)
    code, _, err = run_cli("complete-transfer", "ghost")
    assert code == 1
    assert "not_found" in err


def test_win_unknown_opportunity_exit(run_cli: RunCli) -> None:
    bootstrap_cli(run_cli)
    code, _, err = run_cli("win-opportunity", "ghost")
    assert code == 1
    assert "not_found" in err


def test_issue_unknown_run_exit(run_cli: RunCli) -> None:
    bootstrap_cli(run_cli)
    code, _, err = run_cli("issue-run", "ghost")
    assert code == 1
    assert "not_found" in err


def test_bad_score_threshold_exit(run_cli: RunCli) -> None:
    bootstrap_cli(run_cli)
    code, _, err = run_cli("qualify-lead", "lead1", "--minimum-score-bp", "10001")
    assert code == 2
    assert "bad_value" in err or "out_of_range" in err
