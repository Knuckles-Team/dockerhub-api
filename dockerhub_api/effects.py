# The one effect mechanism for the served surface.
#
# Row CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R008: every served tool carries
# the effect its operation truthfully has. ONE declared mechanism, applied
# once at package import time (``apply()`` from ``dockerhub_api/__init__.py``),
# instead of hand-editing methods one by one:
#
# * the explicit per-method verb table below names every method of the three
#   client classes the generated surface serves (``Api``, ``RegistryApi``,
#   ``ScoutApi`` — public operations and the privatized operations the
#   hand-registered tools serve), each with the HTTP verb its request sends.
#   The table is keyed on the method's own name and applied through the
#   method's own ``__http_method__`` attribute, which is the first thing the
#   SDK's verb resolution reads — so a regenerated or reordered client file
#   cannot silently drop a verb, and the served effect follows the DECLARED
#   HTTP VERB, never the tool name;
# * every method whose declared verb is POST/PUT/PATCH/DELETE carries the
#   explicit ``scion_sdk.mcp.destructive.destructive_operation`` declaration,
#   so its served tool is destructive and gated behind the live caller's
#   confirmation. This connector has no POST used as a read: every
#   POST/PUT/PATCH/DELETE writes, so ``CLEAN_READ_METHODS`` is empty;
# * the value-bearing reads whose payload cannot be closed (the registry
#   config, inspect-with-config and blob reads) are GET-verb methods that
#   carry their ``@destructive_operation`` declaration at their definition
#   site (``api_client_registry.py``) and are served as hand-registered
#   tools (``mcp/hand_served.py``), because the generated surface can never
#   serve a GET-verb method destructive nor carry a closed output model.
#
# The declaration is never a name-token guess: the checker's own name rule is
# only what the served surface has to satisfy on top of this mechanism.

from __future__ import annotations

from typing import Any

from scion_sdk.mcp.destructive import destructive_operation

from dockerhub_api.api.api_client_registry import RegistryApi
from dockerhub_api.api.api_client_scout import ScoutApi
from dockerhub_api.api_client import Api

#: Row: CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R008
#: The explicit per-method verb table: every method of the three client
#: classes the generated surface serves (public operations and the privatized
#: operations the hand-registered tools serve), each with the HTTP verb its
#: request sends.
VERBS: dict[str, str] = {
    # ---- Api: reads stay reads (the SDK serves a GET/HEAD verb read-only). ----
    "check_repository": "HEAD",
    "check_repository_tag": "HEAD",
    "check_repository_tags": "HEAD",
    "export_org_members": "GET",
    "get_access_token": "GET",
    "get_access_tokens": "GET",
    "get_audit_log_actions": "GET",
    "get_audit_logs": "GET",
    "get_group": "GET",
    "get_group_members": "GET",
    "get_groups": "GET",
    "get_org_access_token": "GET",
    "get_org_access_tokens": "GET",
    "get_org_invites": "GET",
    "get_org_members": "GET",
    "get_repositories": "GET",
    "get_repository": "GET",
    "get_repository_tag": "GET",
    "get_repository_tags": "GET",
    "get_scim_resource_type": "GET",
    "get_scim_resource_types": "GET",
    "get_scim_schema": "GET",
    "get_scim_schemas": "GET",
    "get_scim_user": "GET",
    "get_scim_users": "GET",
    # Hand-served configuration reads: privatized client methods whose
    # hand-registered tools serve the closed named models.
    "_get_org_settings": "GET",
    "_get_scim_service_provider_config": "GET",
    # ---- Api: writes, served destructive and gated. ----
    "add_group_member": "POST",
    "assign_repository_group": "POST",
    "bulk_invite": "POST",
    "create_access_token": "POST",
    "create_auth_token": "POST",
    "create_group": "POST",
    "create_org_access_token": "POST",
    "create_repository": "POST",
    "create_scim_user": "POST",
    "delete_access_token": "DELETE",
    "delete_group": "DELETE",
    "delete_invite": "DELETE",
    "delete_org_access_token": "DELETE",
    "login": "POST",
    "patch_group": "PATCH",
    "remove_group_member": "DELETE",
    "remove_org_member": "DELETE",
    "replace_scim_user": "PUT",
    "resend_invite": "PATCH",
    "two_factor_login": "POST",
    "update_access_token": "PATCH",
    "update_group": "PUT",
    "update_immutable_tags": "PATCH",
    "update_org_access_token": "PATCH",
    "update_org_member": "PUT",
    "update_org_settings": "PUT",
    "verify_immutable_tags": "POST",
    # ---- RegistryApi: reads stay reads. ----
    "api_version": "GET",
    "check_blob": "HEAD",
    "check_manifest": "HEAD",
    "get_manifest": "GET",
    "list_platforms": "GET",
    "list_referrers": "GET",
    "list_tags": "GET",
    "resolve_digest": "HEAD",
    # Hand-served value-bearing reads: privatized client methods whose
    # hand-registered tools are destructive behind the confirmation gate.
    # Their @destructive_operation declarations sit at their definition site
    # (the GET verb alone never makes the generated surface serve them
    # destructive).
    "_get_blob": "GET",
    "_get_config": "GET",
    "_inspect": "GET",
    # ---- RegistryApi: writes, served destructive and gated. ----
    "complete_upload": "PUT",
    "delete_blob": "DELETE",
    "delete_manifest": "DELETE",
    "mount_blob": "POST",
    "put_manifest": "PUT",
    "start_upload": "POST",
    "upload_chunk": "PATCH",
    # ---- ScoutApi: reads stay reads. ----
    "compare": "GET",
    "get_cves": "GET",
    "get_image_summary": "GET",
    "get_policy_evaluation": "GET",
    "get_sbom": "GET",
    "list_policies": "GET",
    "list_vulnerabilities": "GET",
}

#: Row: CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R008
#: The provably clean read POSTs. This connector has none: every
#: POST/PUT/PATCH/DELETE it sends writes (it mints, invites, provisions,
#: updates or finalizes), so the set is empty and every write-verb method is
#: declared destructive.
CLEAN_READ_METHODS: frozenset[str] = frozenset()

_WRITE_VERBS = frozenset({"POST", "PUT", "PATCH", "DELETE"})

_CLIENTS = (Api, RegistryApi, ScoutApi)


def apply() -> None:
    """Declare the effect of every served method, once, at import time.

    Sets each tabled method's own ``__http_method__`` and applies the
    explicit destructive declaration to every write-verb method outside the
    clean-read set. Idempotent: applying it twice declares the same
    operations twice.
    """
    for name, verb in VERBS.items():
        method: Any = None
        for client in _CLIENTS:
            method = getattr(client, name, None)
            if method is not None:
                break
        if method is None:
            raise RuntimeError(
                f"effects.VERBS names {name!r}, which no served client class has"
            )
        method.__http_method__ = verb
        if verb in _WRITE_VERBS and name not in CLEAN_READ_METHODS:
            destructive_operation(method)
