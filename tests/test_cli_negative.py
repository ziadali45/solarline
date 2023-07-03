"""CLI refusals: every failure is typed, coded and correctly exited."""

from collections.abc import Callable

import pytest

RunCli = Callable[..., tuple[int, str, str]]


@pytest.fixture()
def seeded(run_cli: RunCli) -> RunCli:
    run_cli("init")
    run_cli(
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
    run_cli(
        "staff",
        "create",
        "vic",
        "--full-name",
        "Vic",
        "--role",
        "viewer",
        "--email",
        "vic@example.com",
    )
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
    return run_cli


def test_unknown_entity_is_argparse_exit(seeded: RunCli) -> None:
    with pytest.raises(SystemExit) as caught:
        seeded("spaceship", "list")
    assert caught.value.code == 2


def test_bad_enum_value_exit_2(seeded: RunCli) -> None:
    code, _, err = seeded(
        "customer",
        "create",
        "x1",
        "--name",
        "X",
        "--kind",
        "castle",
        "--email",
        "x@example.com",
        "--credit-limit-cents",
        "0",
    )
    assert code == 2
    assert "bad_value" in err


def test_missing_reference_exit_1(seeded: RunCli) -> None:
    code, _, err = seeded(
        "site",
        "create",
        "s1",
        "--customer-id",
        "ghost",
        "--address",
        "Nowhere",
        "--latitude-microdeg",
        "0",
        "--longitude-microdeg",
        "0",
        "--mounting",
        "roof",
        "--usable-area-m2",
        "10",
        "--grid-region",
        "north",
    )
    assert code == 1
    assert "not_found" in err


def test_viewer_mutation_exit_1(seeded: RunCli) -> None:
    code, _, err = seeded("customer", "transition", "acme", "--to", "active", actor="vic")
    assert code == 1
    assert "permission_denied" in err


def test_illegal_transition_exit_1(seeded: RunCli) -> None:
    code, _, err = seeded("customer", "transition", "acme", "--to", "on_hold")
    assert code == 1
    assert "bad_transition" in err


def test_duplicate_id_exit_1(seeded: RunCli) -> None:
    code, _, err = seeded(
        "customer",
        "create",
        "acme",
        "--name",
        "Again",
        "--kind",
        "commercial",
        "--email",
        "again@example.com",
        "--credit-limit-cents",
        "0",
    )
    assert code == 1
    assert "duplicate_id" in err


def test_bad_date_in_report_exit_2(seeded: RunCli) -> None:
    code, _, err = seeded("report", "faults", "--as-of", "2027-13-01")
    assert code == 2
    assert "bad_date" in err


def test_search_blank_exit_2(seeded: RunCli) -> None:
    code, _, err = seeded("search", "   ")
    assert code == 2
    assert "bad_value" in err


def test_list_limit_bounds(seeded: RunCli) -> None:
    code, _, err = seeded("customer", "list", "--limit", "0")
    assert code == 2
    assert "bad_value" in err
    code, _, _ = seeded("customer", "list", "--limit", "1001")
    assert code == 2


def test_json_error_shape(seeded: RunCli) -> None:
    code, _, err = seeded("--json", "customer", "show", "ghost")
    assert code == 1
    assert '"error": "not_found"' in err


def test_accept_quote_service_command(seeded: RunCli) -> None:
    seeded(
        "site",
        "create",
        "site1",
        "--customer-id",
        "acme",
        "--address",
        "1 Solar Way",
        "--latitude-microdeg",
        "30044000",
        "--longitude-microdeg",
        "31235700",
        "--mounting",
        "roof",
        "--usable-area-m2",
        "400",
        "--grid-region",
        "north",
    )
    seeded(
        "quote",
        "create",
        "q1",
        "--customer-id",
        "acme",
        "--site-id",
        "site1",
        "--capacity-w",
        "10000",
        "--subtotal-cents",
        "10000.00",
        "--discount-bp",
        "0",
        "--tax-bp",
        "0",
        "--total-cents",
        "10000.00",
        "--valid-until",
        "2027-01-31",
        "--finance",
        "cash",
    )
    code, _, err = seeded(
        "accept-quote",
        "q1",
        "pr1",
        "--manager-id",
        "boss",
        "--planned-start",
        "2027-02-01",
        "--planned-finish",
        "2027-02-12",
    )
    assert code == 1
    assert "quote_not_sent" in err
    seeded("quote", "transition", "q1", "--to", "sent")
    code, out, _ = seeded(
        "accept-quote",
        "q1",
        "pr1",
        "--manager-id",
        "boss",
        "--planned-start",
        "2027-02-01",
        "--planned-finish",
        "2027-02-12",
    )
    assert code == 0
    assert "id=pr1" in out
