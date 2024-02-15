"""Secret resolution: environment, Vault, and typed refusals."""

from typing import Any

import pytest

from solarline import secrets
from solarline.errors import InputError


class FakeVault:
    def __init__(self, data: dict[str, str] | None = None, fail: bool = False) -> None:
        self.data = data or {}
        self.fail = fail
        self.paths: list[str] = []

    def read_secret_version(self, path: str) -> dict[str, Any]:
        self.paths.append(path)
        if self.fail:
            raise RuntimeError("connection refused")
        return {"data": {"data": self.data}}


def test_environment_wins(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("SOLARLINE_SENTRY_DSN", "https://env.example/1")
    assert secrets.sentry_dsn(FakeVault({"dsn": "https://vault.example/2"})) == (
        "https://env.example/1"
    )


def test_unconfigured_is_none(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("SOLARLINE_SENTRY_DSN", raising=False)
    monkeypatch.delenv("SOLARLINE_VAULT_ADDR", raising=False)
    assert secrets.sentry_dsn() is None


def test_vault_reads_dsn(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("SOLARLINE_SENTRY_DSN", raising=False)
    vault = FakeVault({"dsn": "https://vault.example/2"})
    assert secrets.sentry_dsn(vault) == "https://vault.example/2"
    assert vault.paths == ["solarline/sentry"]


def test_vault_custom_path(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("SOLARLINE_SENTRY_DSN", raising=False)
    monkeypatch.setenv("SOLARLINE_VAULT_SECRET_PATH", "ops/prod")
    vault = FakeVault({"dsn": "https://vault.example/2"})
    secrets.sentry_dsn(vault)
    assert vault.paths == ["ops/prod"]


def test_vault_missing_key_refused(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("SOLARLINE_SENTRY_DSN", raising=False)
    with pytest.raises(InputError) as caught:
        secrets.sentry_dsn(FakeVault({}))
    assert caught.value.code == "vault_secret_missing"


def test_vault_unreachable_refused(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("SOLARLINE_SENTRY_DSN", raising=False)
    with pytest.raises(InputError) as caught:
        secrets.sentry_dsn(FakeVault(fail=True))
    assert caught.value.code == "vault_unreachable"
