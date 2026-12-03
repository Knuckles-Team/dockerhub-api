"""Write a minted secret to OpenBao so the value never reaches the model.

The SDK resolves ``openbao://`` references but has no writer, so this is the
narrowest connector-local KV v2 writer. Address, namespace and the unlock token
come from the environment (``OPENBAO_ADDR``, ``OPENBAO_NAMESPACE``,
``OPENBAO_TOKEN_REF`` as an ``env://`` reference); nothing is hard-coded.
"""

from __future__ import annotations

import ipaddress
from urllib.parse import quote, urlsplit

import httpx
from scion_sdk.config import setting
from scion_sdk.credentials.references import parse_secret_reference
from scion_sdk.credentials.resolver import EnvironmentCredentialResolver

#: Connector folder under the apps mount.
CONNECTOR_PATH = "dockerhub-mcp"
SECRET_FIELD = "TOKEN"  # nosec B105 — field name, not a credential


class SecretSinkError(RuntimeError):
    """OpenBao is not configured or refused the write. Never carries a value."""


def _loopback(host: str) -> bool:
    if host.rstrip(".") == "localhost":
        return True
    try:
        return ipaddress.ip_address(host.strip("[]")).is_loopback
    except ValueError:
        return False


class OpenBaoSecretWriter:
    """Writes one field to a KV v2 secret and returns its ``openbao://`` reference."""

    def __init__(
        self,
        address: str,
        token: str,
        *,
        mount: str = "apps",
        namespace: str | None = None,
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        parts = urlsplit(address)
        host = parts.hostname or ""
        if (
            parts.scheme not in {"http", "https"}
            or not host
            or parts.username
            or parts.password
            or parts.query
            or parts.fragment
            or (parts.scheme == "http" and not _loopback(host))
        ):
            raise SecretSinkError("OpenBao address is invalid")
        if not token:
            raise SecretSinkError("OpenBao token is required")
        self._base = address.rstrip("/")
        self._mount = mount
        self._headers = {"X-Vault-Token": token}
        if namespace:
            self._headers["X-Vault-Namespace"] = namespace
        self._transport = transport

    @classmethod
    def from_settings(
        cls, transport: httpx.BaseTransport | None = None
    ) -> OpenBaoSecretWriter:
        address = setting("OPENBAO_ADDR")
        token_setting = str(setting("OPENBAO_TOKEN_REF", "") or "").strip()
        if not address or not token_setting:
            raise SecretSinkError(
                "OpenBao is not configured (OPENBAO_ADDR and OPENBAO_TOKEN_REF)"
            )
        reference = parse_secret_reference(token_setting)
        if reference.scheme != "env":
            raise SecretSinkError("OPENBAO_TOKEN_REF must be an env:// reference")
        return cls(
            str(address),
            EnvironmentCredentialResolver().resolve(reference),
            mount=str(setting("OPENBAO_APPS_MOUNT", "apps")),
            namespace=setting("OPENBAO_NAMESPACE"),
            transport=transport,
        )

    def write(self, name: str, value: str) -> str:
        """Store ``value`` under ``<mount>/dockerhub-mcp/<name>``; return its reference."""
        path = f"{CONNECTOR_PATH}/{name}"
        url = (
            f"{self._base}/v1/{quote(self._mount, safe='')}/data/"
            f"{quote(path, safe='/')}"
        )
        try:
            with httpx.Client(
                timeout=10.0, trust_env=False, transport=self._transport
            ) as client:
                response = client.post(
                    url,
                    headers=self._headers,
                    json={"data": {SECRET_FIELD: value}},
                    follow_redirects=False,
                )
                response.raise_for_status()
        except httpx.HTTPError as exc:
            raise SecretSinkError("OpenBao refused the secret write") from exc
        return f"openbao://{self._mount}/{path}#{SECRET_FIELD}"
