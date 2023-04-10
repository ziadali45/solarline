"""Reconciliation checks pass clean data and catch planted drift."""

from collections.abc import Callable

from solarline import checks
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import as_json, make_quote, seed_site

RunCli = Callable[..., tuple[int, str, str]]


def test_clean_data_passes(engine: Engine, store: Store) -> None:
    seed_site(engine)
    result = checks.run_checks(store, "2027-01-15")
    assert result["failures"] == 0
    assert all(c["status"] == "pass" for c in result["checks"])


def test_quote_line_drift_caught(engine: Engine, store: Store) -> None:
    seed_site(engine)
    make_quote(engine)
    engine.transition("quote", "q1", "sent", "boss")
    result = checks.run_checks(store, "2027-01-15")
    failing = [c for c in result["checks"] if c["status"] == "fail"]
    assert [c["check"] for c in failing] == ["quote_lines_vs_subtotal"]
    assert failing[0]["offenders"][0]["record_id"] == "q1"


def test_expired_warranty_caught(engine: Engine, store: Store) -> None:
    seed_site(engine)
    engine.create(
        "warranty",
        "w1",
        {
            "site_id": "site1",
            "component": "panel",
            "manufacturer": "Helios",
            "starts_on": "2020-01-01",
            "expires_on": "2025-01-01",
            "cover_limit_cents": "100.00",
        },
        "boss",
    )
    result = checks.run_checks(store, "2027-01-15")
    failing = {c["check"] for c in result["checks"] if c["status"] == "fail"}
    assert "warranty_expired_still_active" in failing


def test_check_cli_exit_codes(run_cli: RunCli) -> None:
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
    code, out, _ = run_cli("--json", "check", "--as-of", "2027-01-15")
    assert code == 0
    assert as_json(out)["failures"] == 0  # type: ignore[index]
