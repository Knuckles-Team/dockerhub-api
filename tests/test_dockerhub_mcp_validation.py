"""In-memory MCP server validation: tool registration, action routing,
secret redaction, destructive gating, and toggles."""

import json
import sys

import httpx
import pytest
from fastmcp import Client

import dockerhub_api.auth as hub_auth_module
from tests.conftest import BASE_URL, make_registry_api, make_scout_api
from tests.fake_values import UNIT_PAT

EXPECTED_TOOLS = {
    "dockerhub_get_repositories",
    "dockerhub_get_groups",
    "dockerhub_get_org_members",
    "dockerhub_bulk_invite",
    "dockerhub_delete_group",
    "dockerhub_create_auth_token",
    "dockerhub_create_access_token",
    "dockerhub_get_access_tokens",
    "dockerhub_get_audit_logs",
    "dockerhub_get_scim_users",
    "dockerhub_registry_list_tags",
    "dockerhub_registry_inspect",
    "dockerhub_registry_put_manifest",
    "dockerhub_scout_get_cves",
    "dockerhub_ingest_repositories",
}


@pytest.fixture
def mcp_instance(hub, registry, scout, monkeypatch):
    from dockerhub_api.api_client import Api

    def fake_get_client(**_kwargs):
        from tests.conftest import FakeOpenBao, make_secret_writer

        api = Api(
            url=BASE_URL,
            username="tester",
            password=UNIT_PAT,  # fake test credential
            transport=httpx.MockTransport(hub.handler),
        )
        api.secret_writer = make_secret_writer(FakeOpenBao())
        return api

    monkeypatch.setattr(hub_auth_module, "get_client", fake_get_client)
    monkeypatch.setattr(
        hub_auth_module, "get_registry_client", lambda **_k: make_registry_api(registry)
    )
    monkeypatch.setattr(
        hub_auth_module, "get_scout_client", lambda **_k: make_scout_api(scout)
    )
    monkeypatch.setattr(sys, "argv", ["dockerhub-mcp"])
    from scion_sdk.connector import build_server

    _, mcp = build_server("dockerhub_api", command_args=[])
    return mcp


def tool_payload(result):
    """Extract the structured payload from a fastmcp CallToolResult."""
    if getattr(result, "data", None) is not None:
        return result.data
    if getattr(result, "structured_content", None) is not None:
        return result.structured_content
    return json.loads(result.content[0].text)


async def _call(mcp, name, args, *, confirmed=False):
    async with Client(mcp) as client:
        meta = (
            {"arbora/approval_ref": "test-approval"}
            if confirmed
            else None
        )
        return tool_payload(
            await client.call_tool(name, args, meta=meta)
        )


async def test_all_tools_registered(mcp_instance):
    async with Client(mcp_instance) as client:
        tools = await client.list_tools()
    names = {tool.name for tool in tools}
    assert EXPECTED_TOOLS <= names
    for tool in (t for t in tools if "ingest" not in t.name):
        assert set(tool.input_schema.get("properties", {})) != {"params_json"}


async def test_get_repositories(mcp_instance):
    payload = await _call(
        mcp_instance, "dockerhub_get_repositories", {"namespace": "acme"}
    )
    assert payload["status_code"] == 200
    assert payload["data"]["results"][0]["name"] == "app"
    assert payload["rate_limit"]["limit"] == 180


async def test_auth_jwt_and_minted_pat_are_redacted_on_create(mcp_instance):
    # Row CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R008: creating tokens is a
    # declared write, so the call carries the approval receipt and the
    # explicit confirmation the destructive gate asks for.
    minted = await _call(
        mcp_instance,
        "dockerhub_create_auth_token",
        {"identifier": "tester", "secret": "dckr_pat_unit", "confirm": True},
        confirmed=True,
    )
    created = await _call(
        mcp_instance,
        "dockerhub_create_access_token",
        {"token_label": "ci", "scopes": ["repo:read"], "confirm": True},
        confirmed=True,
    )
    listed = await _call(mcp_instance, "dockerhub_get_access_tokens", {})
    assert minted["data"]["access_token"] == "[REDACTED_SECRET]"
    # The minted PAT goes to OpenBao; the model gets a reference, not a redacted string.
    assert created["secret_ref"].startswith(
        "openbao://apps/dockerhub-mcp/access-tokens/"
    )
    assert "token" not in created["data"]
    assert "dckr_pat_PLAINTEXT" not in json.dumps(listed)


async def test_audit_and_scim(mcp_instance):
    audit = await _call(mcp_instance, "dockerhub_get_audit_logs", {"account": "acme"})
    scim = await _call(
        mcp_instance, "dockerhub_get_scim_users", {"start_index": 1, "count": 5}
    )
    assert audit["data"]["logs"]
    assert scim["data"]["totalResults"] == 1


def test_redact_secrets_helper():
    from dockerhub_api.mcp import REDACTED, redact_secrets

    data = {
        "access_token": "abc",  # fake test credential
        "nested": [{"password": "p", "token": "keepme"}],  # fake test credential
        "ok": 1,
    }
    redacted = redact_secrets(data)
    assert redacted["access_token"] == REDACTED
    assert redacted["nested"][0]["password"] == REDACTED
    assert redacted["nested"][0]["token"] == "keepme"  # not a SECRET_KEY by default
    assert redacted["ok"] == 1


async def test_registry_operations(mcp_instance):
    tags = await _call(mcp_instance, "dockerhub_registry_list_tags", {"repo": "nginx"})
    # Row CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R008: inspect is value-bearing,
    # so the call carries the approval receipt and the explicit confirmation.
    inspected = await _call(
        mcp_instance,
        "dockerhub_registry_inspect",
        {"repo": "nginx", "reference": "latest", "confirm": True},
        confirmed=True,
    )
    assert tags["data"]["tags"] == ["latest", "1.0", "1.1"]
    assert len(inspected["data"]["platforms"]) == 2


async def test_scout_operations(mcp_instance):
    cves = await _call(
        mcp_instance,
        "dockerhub_scout_get_cves",
        {"repo": "myorg/app", "reference": "v1"},
    )
    assert cves["data"]["cves"][0]["id"] == "CVE-2026-0001"


async def test_org_and_teams_operations(mcp_instance):
    members = await _call(mcp_instance, "dockerhub_get_org_members", {"org": "acme"})
    invites = await _call(
        mcp_instance,
        "dockerhub_bulk_invite",
        {"org": "acme", "invitees": ["new@x.io"], "dry_run": True},
    )
    teams = await _call(mcp_instance, "dockerhub_get_groups", {"org": "acme"})
    assert members["data"]["count"] == 2
    assert invites["data"]["dry_run"] is True
    assert teams["data"]["results"][0]["name"] == "platform"


async def test_destructive_operations_are_annotated(mcp_instance):
    async with Client(mcp_instance) as client:
        tools = {t.name: t for t in await client.list_tools()}
    assert tools["dockerhub_delete_group"].annotations.destructive_hint is True
    assert tools["dockerhub_get_repositories"].annotations.read_only_hint is True
