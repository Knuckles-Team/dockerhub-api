"""CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R004: the minted token goes to OpenBao, not the model."""

import json
import logging

import httpx
import pytest
from fastmcp import Client
from mcp.shared.exceptions import MCPError
from scion_sdk.connector import build_server

import dockerhub_api.auth as hub_auth_module
from dockerhub_api.api_client import Api
from dockerhub_api.secret_sink import SecretSinkError
from tests.conftest import BASE_URL, FakeOpenBao, make_secret_writer
from tests.fake_values import UNIT_PAT

TOKEN = "_".join(("dckr", "pat", "PLAINTEXT"))


def _server(hub, bao, monkeypatch):
    def fake_get_client(**_kwargs):
        api = Api(
            url=BASE_URL,
            username="tester",
            password=UNIT_PAT,  # fake test credential
            transport=httpx.MockTransport(hub.handler),
        )
        api.secret_writer = make_secret_writer(bao)
        return api

    monkeypatch.setattr(hub_auth_module, "get_client", fake_get_client)
    monkeypatch.setattr("sys.argv", ["dockerhub-mcp"])
    return build_server("dockerhub_api", command_args=[])[1]


@pytest.mark.spec("CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R004")
async def test_minted_token_goes_to_openbao_not_the_model(
    hub, monkeypatch, caplog, approval_verifier
):
    bao = FakeOpenBao()
    mcp = _server(hub, bao, monkeypatch)
    with caplog.at_level(logging.DEBUG):
        async with Client(mcp) as client:
            with pytest.raises(MCPError, match="approval_required"):
                await client.call_tool(
                    "dockerhub_create_access_token",
                    {"token_label": "ci", "scopes": ["repo:read"]},
                )
            assert not bao.requests
            arguments = {"token_label": "ci", "scopes": ["repo:read"]}
            reference = approval_verifier.issue(
                "dockerhub_create_access_token", arguments
            )
            result = await client.call_tool(
                "dockerhub_create_access_token",
                {**arguments, "confirm": True},
                meta={"arbora/approval_ref": reference},
            )
    served = json.dumps(
        {
            "data": result.data,
            "structured": result.structured_content,
            "content": [c.model_dump(mode="json") for c in result.content],
        },
        default=str,
    )
    payload = result.structured_content
    assert (
        payload["secret_ref"]
        == "openbao://apps/dockerhub-mcp/access-tokens/pat-2#TOKEN"
    )
    assert payload["expires_at"] == "2027-01-01T00:00:00Z"
    assert TOKEN not in served
    assert "REDACTED" not in served
    assert TOKEN not in caplog.text
    ledgers = [str(getattr(m, "_ledger", "")) for m in getattr(mcp, "middleware", [])]
    assert all(TOKEN not in entry for entry in ledgers)
    # OpenBao received the value exactly once, at the apps path.
    assert len(bao.requests) == 1
    assert bao.secrets["apps/data/dockerhub-mcp/access-tokens/pat-2"] == {
        "TOKEN": TOKEN
    }
    assert bao.requests[0].headers["X-Vault-Token"] == "bao-unlock"


def test_unconfigured_openbao_fails_before_minting(hub, api, monkeypatch):
    for name in ("OPENBAO_ADDR", "OPENBAO_TOKEN_REF"):
        monkeypatch.delenv(name, raising=False)
    with pytest.raises(SecretSinkError):
        api.create_access_token(token_label="ci", scopes=["repo:read"])
    assert not [r for r in hub.requests if r.method == "POST"]


def test_failed_write_revokes_the_minted_token_without_leaking_it(hub, api):
    api.secret_writer = make_secret_writer(FakeOpenBao(status=403))
    with pytest.raises(SecretSinkError) as err:
        api.create_access_token(token_label="ci", scopes=["repo:read"])
    assert TOKEN not in str(err.value)
    assert hub.requests[-1].method == "DELETE"


@pytest.mark.spec("CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R005")
async def test_minted_org_token_goes_to_openbao_not_the_model(
    hub, monkeypatch, caplog, approval_verifier
):
    """CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R005."""
    bao = FakeOpenBao()
    mcp = _server(hub, bao, monkeypatch)
    org_token = "_".join(("dckr", "oat", "PLAINTEXT"))
    with caplog.at_level(logging.DEBUG):
        async with Client(mcp) as client:
            args = {
                "org": "acme",
                "label": "bot",
                "expires_at": "2027-01-01T00:00:00Z",
            }
            with pytest.raises(MCPError, match="approval_required"):
                await client.call_tool("dockerhub_create_org_access_token", args)
            assert not bao.requests
            reference = approval_verifier.issue(
                "dockerhub_create_org_access_token", args
            )
            result = await client.call_tool(
                "dockerhub_create_org_access_token",
                {**args, "confirm": True},
                meta={"arbora/approval_ref": reference},
            )
    served = json.dumps(
        {
            "data": result.data,
            "structured": result.structured_content,
            "content": [c.model_dump(mode="json") for c in result.content],
        },
        default=str,
    )
    payload = result.structured_content
    assert payload["secret_ref"] == (
        "openbao://apps/dockerhub-mcp/org-access-tokens/acme/oat-2#TOKEN"
    )
    assert payload["expires_at"] == "2027-01-01T00:00:00Z"
    assert org_token not in served and "REDACTED" not in served
    assert org_token not in caplog.text
    ledgers = [str(getattr(m, "_ledger", "")) for m in getattr(mcp, "middleware", [])]
    assert all(org_token not in entry for entry in ledgers)
    assert len(bao.requests) == 1
    assert bao.secrets["apps/data/dockerhub-mcp/org-access-tokens/acme/oat-2"] == {
        "TOKEN": org_token
    }
