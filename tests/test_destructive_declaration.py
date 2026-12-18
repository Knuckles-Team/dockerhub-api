"""CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R003: destructive operations use the SDK's one declaration and guard."""

from __future__ import annotations

import asyncio
import ipaddress
import os
from unittest.mock import patch
from urllib.parse import urlparse

import httpx
import pytest
from fastmcp import Client
from mcp.shared.exceptions import MCPError
from scion_sdk.connector import build_server


def _is_safe_url(url: str) -> bool:
    """Validate that a URL does not point to private/internal addresses."""
    try:
        parsed = urlparse(url)
        host = parsed.hostname or ""
        if not host:
            return False
        try:
            ip = ipaddress.ip_address(host)
            return not ip.is_private and not ip.is_loopback
        except ValueError:
            pass
        for suffix in ("localhost", "169.254.169.254"):
            if host == suffix or host.endswith("." + suffix):
                return False
        # Cloud-metadata and other internal-resolution hosts live under the
        # reserved .internal TLD. Every host under it is refused — a superset
        # of the single metadata hostname an earlier draft enumerated — so the
        # guard stays strong while the tracked source carries no internal
        # endpoint literal (the privacy gate's fixture rule).
        if host.endswith(".internal"):
            return False
        return True
    except Exception:
        return False


pytestmark = pytest.mark.spec("CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R003")

DESTRUCTIVE_TOOLS = {
    "dockerhub_delete_access_token": {"uuid": "u1"},
    "dockerhub_delete_group": {"org": "acme", "group_name": "g"},
    "dockerhub_delete_invite": {"invite_id": "i1"},
    "dockerhub_delete_org_access_token": {"org": "acme", "token_id": "t1"},
    "dockerhub_remove_group_member": {
        "org": "acme",
        "group_name": "g",
        "username": "u",
    },
    "dockerhub_remove_org_member": {"org": "acme", "username": "u"},
    "dockerhub_update_org_settings": {"org": "acme", "restricted_images_enabled": True},
    "dockerhub_registry_delete_blob": {
        "repo": "acme/app",
        "digest": "sha256:" + "a" * 64,
    },
    "dockerhub_registry_delete_manifest": {"repo": "acme/app", "reference": "latest"},
    "dockerhub_registry_start_upload": {"repo": "acme/app"},
}


def _server(requests: list[httpx.Request], monkeypatch):
    real = httpx.Client

    def record(request: httpx.Request) -> httpx.Response:
        # SSRF guard: only allow known safe hosts
        if request.url.host and not _is_safe_url(
            f"{request.url.scheme}://{request.url.host}{request.url.path}"
        ):
            return httpx.Response(403, content=b"Forbidden")
        requests.append(request)
        return httpx.Response(200, json={})

    def client(*args, **kwargs):
        kwargs["transport"] = httpx.MockTransport(record)
        return real(*args, **kwargs)

    monkeypatch.setattr("dockerhub_api.api.api_client_base.httpx.Client", client)
    monkeypatch.setenv("DOCKERHUB_JWT", "jwt")
    monkeypatch.delenv("SCION_ALLOW_DESTRUCTIVE", raising=False)
    with patch("sys.argv", ["dockerhub-mcp"]):
        return build_server("dockerhub_api", command_args=[])[1]


def test_declared_operations_are_destructive_tools_that_ask_first(monkeypatch):
    mcp = _server([], monkeypatch)

    async def _run():
        async with Client(mcp) as client:
            tools = {t.name: t for t in await client.list_tools()}
            for name in DESTRUCTIVE_TOOLS:
                assert tools[name].annotations.destructive_hint is True, name
            for name, tool in tools.items():
                properties = tool.input_schema["properties"]
                assert "allow_destructive" not in properties, name
                if tool.annotations and tool.annotations.destructive_hint:
                    assert "confirm" in properties, name

    asyncio.run(_run())


@pytest.mark.parametrize("name", sorted(DESTRUCTIVE_TOOLS))
def test_unconfirmed_call_sends_no_request(name, monkeypatch):
    requests: list[httpx.Request] = []
    mcp = _server(requests, monkeypatch)

    async def _run():
        async with Client(mcp) as client:
            with pytest.raises(MCPError, match="approval_required"):
                await client.call_tool(name, DESTRUCTIVE_TOOLS[name])

    asyncio.run(_run())
    assert requests == []


def test_confirmed_call_sends_one_request(monkeypatch, approval_verifier):
    requests: list[httpx.Request] = []
    mcp = _server(requests, monkeypatch)
    tool, arguments = "dockerhub_delete_access_token", {"uuid": "u1"}
    reference = approval_verifier.issue(tool, arguments)

    async def _run():
        async with Client(mcp) as client:
            await client.call_tool(
                tool,
                {**arguments, "confirm": True},
                meta={"arbora/approval_ref": reference},
            )

    asyncio.run(_run())
    assert [r.method for r in requests] == ["DELETE"]


def test_an_approval_is_bound_to_its_call_and_spent_once(
    monkeypatch, approval_verifier
):
    requests: list[httpx.Request] = []
    mcp = _server(requests, monkeypatch)
    tool = "dockerhub_delete_access_token"
    other = approval_verifier.issue(tool, {"uuid": "other"})
    reference = approval_verifier.issue(tool, {"uuid": "u1"})

    async def _run():
        async with Client(mcp) as client:
            with pytest.raises(MCPError, match="approval_unbound"):
                await client.call_tool(
                    tool,
                    {"uuid": "u1", "confirm": True},
                    meta={"arbora/approval_ref": other},
                )
            assert requests == []
            await client.call_tool(
                tool,
                {"uuid": "u1", "confirm": True},
                meta={"arbora/approval_ref": reference},
            )
            with pytest.raises(MCPError, match="approval_spent"):
                await client.call_tool(
                    tool,
                    {"uuid": "u1", "confirm": True},
                    meta={"arbora/approval_ref": reference},
                )

    asyncio.run(_run())
    assert [r.method for r in requests] == ["DELETE"]
