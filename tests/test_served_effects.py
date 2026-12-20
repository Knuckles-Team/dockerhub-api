"""The served surface: every tool's effect, declared and enumerated.

Row CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R008: every read tool returning
configuration or credential-capable data has a closed named output model;
value-bearing tools are destructive; every write tool is explicitly declared
destructive. The table below is the explicit tool-to-effect table over ALL
served tools: a tool that leaves the table, or an annotation that leaves the
table, fails. The served effects follow the DECLARED HTTP VERB (and the
explicit declaration on the method), never the tool name.
"""

import secrets
import sys
from types import SimpleNamespace
from typing import Any

import httpx
import pytest
from fastmcp import Client
from mcp.shared.exceptions import MCPError
from scion_sdk.mcp.destructive import is_declared_destructive

from dockerhub_api import effects
from dockerhub_api.api.api_client_registry import RegistryApi
from dockerhub_api.api.api_client_scout import ScoutApi
from dockerhub_api.api_client import Api
from dockerhub_api.closed_views import (
    OrgSettingsView,
    RestrictedImagesView,
    ScimServiceProviderConfigView,
)
from tests.conftest import (
    FakeOpenBao,
    make_api,
    make_registry_api,
    make_scout_api,
    make_secret_writer,
)

pytestmark = pytest.mark.spec("CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R008")

#: The explicit tool-to-effect table over ALL served tools:
#: tool name -> (read_only_hint, destructive_hint, the client method behind
#: it, or None for the hand-registered knowledge-graph tool that has no
#: client method). Reads stay reads; every write and every value-bearing
#: read is served destructive and NOT read-only (the declared verb and the
#: explicit declaration decide, never the name); the configuration reads
#: serve closed named models.
EFFECT_TABLE: dict[str, tuple[bool, bool, str | None]] = {
    # ---- Provably clean reads, served read-only. ----
    "dockerhub_check_repository": (True, False, "check_repository"),
    "dockerhub_check_repository_tag": (True, False, "check_repository_tag"),
    "dockerhub_check_repository_tags": (True, False, "check_repository_tags"),
    "dockerhub_export_org_members": (True, False, "export_org_members"),
    "dockerhub_get_access_token": (True, False, "get_access_token"),
    "dockerhub_get_access_tokens": (True, False, "get_access_tokens"),
    "dockerhub_get_audit_log_actions": (True, False, "get_audit_log_actions"),
    "dockerhub_get_audit_logs": (True, False, "get_audit_logs"),
    "dockerhub_get_group": (True, False, "get_group"),
    "dockerhub_get_group_members": (True, False, "get_group_members"),
    "dockerhub_get_groups": (True, False, "get_groups"),
    "dockerhub_get_org_access_token": (True, False, "get_org_access_token"),
    "dockerhub_get_org_access_tokens": (True, False, "get_org_access_tokens"),
    "dockerhub_get_org_invites": (True, False, "get_org_invites"),
    "dockerhub_get_org_members": (True, False, "get_org_members"),
    "dockerhub_get_repositories": (True, False, "get_repositories"),
    "dockerhub_get_repository": (True, False, "get_repository"),
    "dockerhub_get_repository_tag": (True, False, "get_repository_tag"),
    "dockerhub_get_repository_tags": (True, False, "get_repository_tags"),
    "dockerhub_get_scim_resource_type": (True, False, "get_scim_resource_type"),
    "dockerhub_get_scim_resource_types": (True, False, "get_scim_resource_types"),
    "dockerhub_get_scim_schema": (True, False, "get_scim_schema"),
    "dockerhub_get_scim_schemas": (True, False, "get_scim_schemas"),
    "dockerhub_get_scim_user": (True, False, "get_scim_user"),
    "dockerhub_get_scim_users": (True, False, "get_scim_users"),
    # Configuration reads with closed named models, served read-only.
    # Hand-registered tools over the privatized client methods.
    "dockerhub_get_org_settings": (True, False, "_get_org_settings"),
    "dockerhub_get_scim_service_provider_config": (
        True,
        False,
        "_get_scim_service_provider_config",
    ),
    # The knowledge-graph ingest tool: reads the vendor API over GET and
    # never mutates it; the KG upserts are the agent's own store.
    "dockerhub_ingest_repositories": (True, False, None),
    # Local introspection on the base-infra class (no HTTP verb, never
    # served by the generated surface), served read-only by the admin tools.
    "hub_admin_rate_limit": (True, False, "get_rate_limit"),
    "hub_admin_whoami": (True, False, "whoami"),
    "dockerhub_registry_api_version": (True, False, "api_version"),
    "dockerhub_registry_check_blob": (True, False, "check_blob"),
    "dockerhub_registry_check_manifest": (True, False, "check_manifest"),
    "dockerhub_registry_get_manifest": (True, False, "get_manifest"),
    "dockerhub_registry_list_platforms": (True, False, "list_platforms"),
    "dockerhub_registry_list_referrers": (True, False, "list_referrers"),
    "dockerhub_registry_list_tags": (True, False, "list_tags"),
    "dockerhub_registry_resolve_digest": (True, False, "resolve_digest"),
    "dockerhub_scout_compare": (True, False, "compare"),
    "dockerhub_scout_get_cves": (True, False, "get_cves"),
    "dockerhub_scout_get_image_summary": (True, False, "get_image_summary"),
    "dockerhub_scout_get_policy_evaluation": (True, False, "get_policy_evaluation"),
    "dockerhub_scout_get_sbom": (True, False, "get_sbom"),
    "dockerhub_scout_list_policies": (True, False, "list_policies"),
    "dockerhub_scout_list_vulnerabilities": (True, False, "list_vulnerabilities"),
    # ---- Value-bearing reads: a free-form payload that can hold a
    # secret-capable value. Served destructive behind the confirmation
    # gate; the real content is returned.
    "dockerhub_registry_get_blob": (False, True, "_get_blob"),
    "dockerhub_registry_get_config": (False, True, "_get_config"),
    "dockerhub_registry_inspect": (False, True, "_inspect"),
    # ---- Writes whose names carry no write token or say read: served
    # destructive by their DECLARED VERB, never by the name.
    "dockerhub_verify_immutable_tags": (False, True, "verify_immutable_tags"),
    # ---- Writes, served destructive and gated. ----
    "dockerhub_add_group_member": (False, True, "add_group_member"),
    "dockerhub_assign_repository_group": (False, True, "assign_repository_group"),
    "dockerhub_bulk_invite": (False, True, "bulk_invite"),
    "dockerhub_create_access_token": (False, True, "create_access_token"),
    "dockerhub_create_auth_token": (False, True, "create_auth_token"),
    "dockerhub_create_group": (False, True, "create_group"),
    "dockerhub_create_org_access_token": (False, True, "create_org_access_token"),
    "dockerhub_create_repository": (False, True, "create_repository"),
    "dockerhub_create_scim_user": (False, True, "create_scim_user"),
    "dockerhub_delete_access_token": (False, True, "delete_access_token"),
    "dockerhub_delete_group": (False, True, "delete_group"),
    "dockerhub_delete_invite": (False, True, "delete_invite"),
    "dockerhub_delete_org_access_token": (False, True, "delete_org_access_token"),
    "dockerhub_login": (False, True, "login"),
    "dockerhub_patch_group": (False, True, "patch_group"),
    "dockerhub_remove_group_member": (False, True, "remove_group_member"),
    "dockerhub_remove_org_member": (False, True, "remove_org_member"),
    "dockerhub_replace_scim_user": (False, True, "replace_scim_user"),
    "dockerhub_resend_invite": (False, True, "resend_invite"),
    "dockerhub_two_factor_login": (False, True, "two_factor_login"),
    "dockerhub_update_access_token": (False, True, "update_access_token"),
    "dockerhub_update_group": (False, True, "update_group"),
    "dockerhub_update_immutable_tags": (False, True, "update_immutable_tags"),
    "dockerhub_update_org_access_token": (False, True, "update_org_access_token"),
    "dockerhub_update_org_member": (False, True, "update_org_member"),
    "dockerhub_update_org_settings": (False, True, "update_org_settings"),
    "dockerhub_registry_complete_upload": (False, True, "complete_upload"),
    "dockerhub_registry_delete_blob": (False, True, "delete_blob"),
    "dockerhub_registry_delete_manifest": (False, True, "delete_manifest"),
    "dockerhub_registry_mount_blob": (False, True, "mount_blob"),
    "dockerhub_registry_put_manifest": (False, True, "put_manifest"),
    "dockerhub_registry_start_upload": (False, True, "start_upload"),
    "dockerhub_registry_upload_chunk": (False, True, "upload_chunk"),
}

#: The exact field names of every closed named model a configuration read
#: serves. No field is named secret, token, password, key or credential.
_SCIM_CONFIG_FIELDS = {
    "schemas",
    "patch",
    "bulk",
    "filter",
    "sort",
    "etag",
    "authenticationSchemes",
}
_ORG_SETTINGS_FIELDS = {"restricted_images"}
_RESTRICTED_IMAGES_FIELDS = {
    "enabled",
    "allow_official_images",
    "allow_verified_publishers",
}

CLOSED_MODELS: dict[str, set[str]] = {
    "dockerhub_get_scim_service_provider_config": _SCIM_CONFIG_FIELDS,
    "dockerhub_get_org_settings": _ORG_SETTINGS_FIELDS,
}

_FORBIDDEN_FIELD_WORDS = ("secret", "token", "password", "key", "credential")

_WRITE_VERBS = frozenset({"POST", "PUT", "PATCH", "DELETE"})


def _client_for(tool_name: str) -> type:
    """The client class a served tool's method lives on."""
    if tool_name.startswith("dockerhub_registry_"):
        return RegistryApi
    if tool_name.startswith("dockerhub_scout_"):
        return ScoutApi
    return Api


def _annotation_violations(served: dict[str, Any]) -> list[str]:
    """Every way the served surface can leave the effect table."""
    violations: list[str] = []
    for name in sorted(set(served) - set(EFFECT_TABLE)):
        violations.append(f"{name}: served tool is not in the effect table")
    for name in sorted(set(EFFECT_TABLE) - set(served)):
        violations.append(f"{name}: effect-table tool is not served")
    for name, (read_only, destructive, _method) in EFFECT_TABLE.items():
        if name not in served:
            continue
        tool = served[name]
        if tool.annotations is None:
            violations.append(f"{name}: no annotations (no declared effect)")
            continue
        if tool.annotations.read_only_hint is not read_only:
            violations.append(
                f"{name}: read_only_hint {tool.annotations.read_only_hint!r} "
                f"is not the declared {read_only!r}"
            )
        if tool.annotations.destructive_hint is not destructive:
            violations.append(
                f"{name}: destructive_hint {tool.annotations.destructive_hint!r} "
                f"is not the declared {destructive!r}"
            )
    return violations


def _build_server(hub, registry, scout, monkeypatch, *, hub_handler=None):
    """A server whose client factories return the mocked clients."""
    import dockerhub_api.auth as hub_auth

    if hub_handler is None:
        hub_handler = hub.handler

    def fake_get_client(**_kwargs):
        api = make_api(hub, transport=httpx.MockTransport(hub_handler))
        api.secret_writer = make_secret_writer(FakeOpenBao())
        return api

    monkeypatch.setattr(hub_auth, "get_client", fake_get_client)
    monkeypatch.setattr(
        hub_auth, "get_registry_client", lambda **_k: make_registry_api(registry)
    )
    monkeypatch.setattr(
        hub_auth, "get_scout_client", lambda **_k: make_scout_api(scout)
    )
    monkeypatch.delenv("SCION_ALLOW_DESTRUCTIVE", raising=False)
    monkeypatch.setattr(sys, "argv", ["dockerhub-mcp"])
    from scion_sdk.connector import build_server

    return build_server("dockerhub_api", command_args=[])[1]


@pytest.fixture
def mcp(hub, registry, scout, monkeypatch):
    return _build_server(hub, registry, scout, monkeypatch)


async def _served_tools(mcp) -> dict[str, Any]:
    async with Client(mcp) as client:
        return {tool.name: tool for tool in await client.list_tools()}


# spec: CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R008
async def test_every_served_tool_matches_the_effect_table(mcp):
    served = await _served_tools(mcp)
    assert _annotation_violations(served) == [], (
        "the served surface must equal the declared effect table exactly; "
        "a tool that leaves the table, or an annotation that leaves it, fails"
    )


# spec: CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R008
def test_a_tool_outside_the_table_fails_the_table():
    class _FakeTool:
        def __init__(self, read_only: bool, destructive: bool):
            self.annotations = SimpleNamespace(
                read_only_hint=read_only, destructive_hint=destructive
            )

    # The real surface, plus one undeclared tool and one drifted annotation.
    served = {
        name: _FakeTool(read_only, destructive)
        for name, (read_only, destructive, _method) in EFFECT_TABLE.items()
    }
    assert _annotation_violations(served) == []

    served["dockerhub_brand_new_tool"] = _FakeTool(True, False)
    violations = _annotation_violations(served)
    assert any("dockerhub_brand_new_tool" in v for v in violations), (
        "an undeclared tool must fail the table"
    )

    del served["dockerhub_brand_new_tool"]
    served["dockerhub_login"].annotations.read_only_hint = True
    violations = _annotation_violations(served)
    assert any("dockerhub_login" in v for v in violations), (
        "a drifted annotation must fail the table"
    )


# spec: CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R008
def test_every_destructive_tool_carries_an_explicit_declaration():
    for name, (_read_only, destructive, method_name) in EFFECT_TABLE.items():
        if method_name is None:
            continue
        method = getattr(_client_for(name), method_name)
        if destructive:
            assert is_declared_destructive(method), (
                f"{name}: {method_name} has no explicit @destructive_operation "
                "declaration"
            )
        else:
            assert not is_declared_destructive(method), (
                f"{name}: a clean read is declared destructive"
            )


# spec: CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R008
async def test_the_declared_verb_decides_the_served_effect(mcp):
    served = await _served_tools(mcp)
    for name, (_read_only, _destructive, method_name) in EFFECT_TABLE.items():
        if method_name is None:
            continue
        method = getattr(_client_for(name), method_name)
        if method_name in ("whoami", "get_rate_limit"):
            # Base-infra local introspection: no HTTP verb, never served by
            # the generated surface; the admin tools serve it read-only.
            assert method_name not in effects.VERBS
            assert served[name].annotations.read_only_hint is True
            continue
        verb = method.__http_method__
        assert effects.VERBS[method_name] == verb, (
            f"{name}: the verb table and the method's own __http_method__ differ"
        )
        expected_destructive = verb in _WRITE_VERBS or is_declared_destructive(
            method
        )
        assert served[name].annotations.destructive_hint is expected_destructive, (
            f"{name}: the served effect does not follow the declared verb {verb}"
        )
        assert served[name].annotations.read_only_hint is not expected_destructive, (
            f"{name}: a destructive tool is served read-only"
        )
    # The verb table covers every method the generated surface serves.
    tabled = {
        method for (_ro, _dest, method) in EFFECT_TABLE.values() if method
    }
    assert set(effects.VERBS) == tabled - {"whoami", "get_rate_limit"}, (
        "the verb table must name every generated-served method exactly"
    )


# spec: CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R008
async def test_the_config_reads_serve_closed_named_models(mcp):
    served = await _served_tools(mcp)
    for name, fields in CLOSED_MODELS.items():
        tool = served[name]
        schema = tool.output_schema or {}
        properties = schema.get("properties") or {}
        assert set(properties) == fields, (
            f"{name}: the served fields differ from the closed model"
        )
        assert schema.get("additionalProperties") is not True, (
            f"{name}: the served schema is open (additionalProperties)"
        )
        for field in sorted(fields):
            folded = field.casefold()
            assert not any(word in folded for word in _FORBIDDEN_FIELD_WORDS), (
                f"{name}: model field {field!r} is secret-shaped"
            )
    # The org settings model's nested block is closed too (the served
    # schema inlines the nested model).
    schema = served["dockerhub_get_org_settings"].output_schema or {}
    nested = (schema.get("properties") or {}).get("restricted_images") or {}
    assert nested.get("type") == "object", (
        "the nested settings block must be a named model's schema"
    )
    assert set(nested.get("properties") or {}) == _RESTRICTED_IMAGES_FIELDS
    assert nested.get("additionalProperties") is not True, (
        "the nested settings schema is open (additionalProperties)"
    )
    for field in sorted(_RESTRICTED_IMAGES_FIELDS):
        folded = field.casefold()
        assert not any(word in folded for word in _FORBIDDEN_FIELD_WORDS), (
            f"model field {field!r} is secret-shaped"
        )


# spec: CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R008
def test_the_closed_models_have_exactly_the_allowlisted_fields():
    assert set(ScimServiceProviderConfigView.model_fields) == _SCIM_CONFIG_FIELDS
    assert set(OrgSettingsView.model_fields) == _ORG_SETTINGS_FIELDS
    assert set(RestrictedImagesView.model_fields) == _RESTRICTED_IMAGES_FIELDS
    for model in (
        ScimServiceProviderConfigView,
        OrgSettingsView,
        RestrictedImagesView,
    ):
        for field in model.model_fields:
            folded = field.casefold()
            assert not any(word in folded for word in _FORBIDDEN_FIELD_WORDS), (
                f"{model.__name__}: field {field!r} is secret-shaped"
            )


# spec: CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R008
def test_a_new_upstream_field_cannot_leak_through_a_closed_model():
    # The secret-like value is minted at run time, never a literal.
    minted = secrets.token_hex(16)

    scim = ScimServiceProviderConfigView.from_upstream(
        {
            "schemas": [
                "urn:ietf:params:scim:schemas:core:2.0:ServiceProviderConfig"
            ],
            "patch": {"supported": False},
            "bulk": {"supported": True, "maxOperations": 1000},
            "filter": {"supported": True, "maxResults": 200},
            "sort": {"supported": False},
            "etag": {"supported": True},
            "authenticationSchemes": [],
            # New upstream fields shaped like secrets:
            "client_secret": minted,
            "access_token": minted,
            "changePassword": {"supported": True},
        }
    )
    assert set(scim.model_dump()) == _SCIM_CONFIG_FIELDS
    assert minted not in scim.model_dump_json(), "a new upstream field leaked"

    org = OrgSettingsView.from_upstream(
        {
            "restricted_images": {
                "enabled": True,
                "allow_official_images": True,
                "allow_verified_publishers": True,
                "secret_key": minted,
            },
            "api_key": minted,
        }
    )
    assert set(org.model_dump()) == _ORG_SETTINGS_FIELDS
    assert set(org.restricted_images.model_dump()) == _RESTRICTED_IMAGES_FIELDS
    assert minted not in org.model_dump_json(), "a new upstream field leaked"


# spec: CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R008
async def test_a_modeled_tool_returns_the_model_not_the_raw_payload(
    hub, registry, scout, monkeypatch
):
    # The upstream grows a secret-shaped field, minted at run time; the
    # served tool must still return exactly the closed model.
    minted = secrets.token_hex(16)

    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path.endswith("/ServiceProviderConfig"):
            return httpx.Response(
                200,
                json={
                    "schemas": [
                        "urn:ietf:params:scim:schemas:core:2.0:ServiceProviderConfig"
                    ],
                    "patch": {"supported": False},
                    "bulk": {
                        "supported": True,
                        "maxOperations": 1000,
                        "maxPayloadSize": 2000000,
                    },
                    "filter": {"supported": True, "maxResults": 200},
                    "sort": {"supported": False},
                    "etag": {"supported": True},
                    "authenticationSchemes": [
                        {
                            "type": "oauthbearertoken",
                            "name": "OAuth Bearer Token",
                            "description": "Uses Bearer HTTP authorization scheme",
                            "specUri": "https://datatracker.ietf.org/doc/html/rfc6750",
                            "primary": True,
                        }
                    ],
                    # A new secret-shaped field the upstream added:
                    "client_secret": minted,
                    "oauth_token_endpoint": minted,
                },
            )
        return hub.handler(request)

    mcp = _build_server(hub, registry, scout, monkeypatch, hub_handler=handler)
    async with Client(mcp) as client:
        result = await client.call_tool(
            "dockerhub_get_scim_service_provider_config", {}
        )
    served_shape = result.structured_content
    if served_shape is None:
        served_shape = result.data
    assert set(served_shape) == _SCIM_CONFIG_FIELDS, (
        "the served tool must return the closed model, never the raw "
        "upstream payload"
    )
    assert minted not in str(served_shape), "a new upstream field leaked through"


# spec: CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R008
async def test_a_destructive_call_is_refused_without_confirmation(mcp):
    approval = {"arbora/approval_ref": "test-approval"}

    async def _call(name: str, arguments: dict[str, Any], *, meta=None):
        async with Client(mcp) as client:
            return await client.call_tool(name, arguments, meta=meta)

    # The approval layer comes first: a destructive tool with no approval
    # receipt is refused before the tool runs.
    with pytest.raises(MCPError, match="approval_required"):
        await _call(
            "dockerhub_registry_get_config",
            {"repo": "nginx", "reference": "latest"},
        )

    # A value-bearing read: with the receipt the tool's own confirmation
    # gate runs, and an unconfirmed call is refused before the client runs.
    refused = await _call(
        "dockerhub_registry_get_config",
        {"repo": "nginx", "reference": "latest"},
        meta=approval,
    )
    assert refused.structured_content.get("cancelled") is True, (
        "a value-bearing tool ran unconfirmed"
    )
    assert refused.structured_content.get("operation") == "get_config"

    done = await _call(
        "dockerhub_registry_get_config",
        {"repo": "nginx", "reference": "latest", "confirm": True},
        meta=approval,
    )
    assert done.structured_content.get("cancelled") is not True, (
        "a confirmed value-bearing call did not run"
    )

    # A write tool: the same gate, and a confirmed call runs.
    refused = await _call(
        "dockerhub_registry_delete_blob",
        {"repo": "nginx", "digest": "sha256:" + "c" * 64},
        meta=approval,
    )
    assert refused.structured_content.get("cancelled") is True, (
        "a write ran unconfirmed"
    )
    assert refused.structured_content.get("operation") == "delete_blob"

    done = await _call(
        "dockerhub_update_org_settings",
        {"org": "acme", "restricted_images_enabled": True, "confirm": True},
        meta=approval,
    )
    assert done.structured_content.get("cancelled") is not True, (
        "a confirmed write did not run"
    )
