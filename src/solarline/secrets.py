"""Secret resolution: environment first, HashiCorp Vault when configured.

The only secret Solarline needs is the optional error-tracking DSN.
Operators may inject it directly through the environment, or point
``SOLARLINE_VAULT_ADDR`` at a Vault server and let the DSN be read
from the KV path ``SOLARLINE_VAULT_SECRET_PATH`` (default
``solarline/sentry``) with the token in ``SOLARLINE_VAULT_TOKEN``.
A configured-but-unreachable Vault is a typed refusal, never a
silent fallback to no secret.
"""

from __future__ import annotations

import os
from typing import Any, Protocol

try:
    import hvac
    import hvac.exceptions
except ImportError:  # optional dependency, only needed with Vault
    hvac = None  # type: ignore[assignment]

from solarline import errors


class VaultClient(Protocol):
    """The slice of the hvac client this module depends on."""

    def read_secret_version(self, path: str) -> dict[str, Any]:
        """Return one KV v2 secret version payload."""
        ...


def _vault_client() -> VaultClient:
    if hvac is None:
        raise errors.RefusalError("secret_unavailable", "hvac is not installed for Vault access")
    client = hvac.Client(
        url=os.environ["SOLARLINE_VAULT_ADDR"],
        token=os.environ.get("SOLARLINE_VAULT_TOKEN"),
    )
    return client.secrets.kv.v2  # type: ignore[no-any-return]


def resolve_secret(env_name: str, vault_key: str, client: VaultClient | None = None) -> str | None:
    """Resolve one secret from the environment or Vault.

    The environment wins when set, so local runs need no Vault. When
    only Vault is configured, a missing key or unreachable server
    raises instead of quietly disabling the feature the secret feeds.
    """
    direct = os.environ.get(env_name)
    if direct:
        return direct
    if client is None and not os.environ.get("SOLARLINE_VAULT_ADDR"):
        return None
    path = os.environ.get("SOLARLINE_VAULT_SECRET_PATH", "solarline/sentry")
    vault_errors: tuple[type[BaseException], ...] = (OSError,)
    if client is None and hvac is not None:
        vault_errors = (hvac.exceptions.VaultError, OSError)
    try:
        payload = (client or _vault_client()).read_secret_version(path)
    except vault_errors as error:
        raise errors.InputError("vault_unreachable", f"vault read failed: {error}") from None
    data = payload.get("data", {}).get("data", {})
    value = data.get(vault_key)
    if not isinstance(value, str) or not value:
        raise errors.InputError("vault_secret_missing", f"vault path {path} has no {vault_key}")
    return value


def sentry_dsn(client: VaultClient | None = None) -> str | None:
    """The error-tracking DSN from environment or Vault, if configured."""
    return resolve_secret("SOLARLINE_SENTRY_DSN", "dsn", client)
