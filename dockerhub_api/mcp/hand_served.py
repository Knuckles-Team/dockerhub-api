# Hand-registered tools for the operations the generated surface cannot serve
# correctly.
#
# Row CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R008. Why hand-served: the SDK
# derives a generated operation tool's annotations from its HTTP verb (a
# GET/HEAD verb is served read-only and can never be served destructive) and,
# with the connector's result coercer set, its output schema from plain-JSON
# return hints only. So a generated tool can neither serve a closed named
# model nor state an effect the verb rule contradicts. The connector therefore
# privatizes these client methods (the generated surface skips private names)
# and serves each tool here with:
#
# * an explicit effect annotation, stated from the operation's truth and the
#   explicit declaration on its client method: the served effect follows the
#   declaration, never the tool name, so a destructive operation is served
#   destructive and NOT read-only (a tool that is read-only cannot be
#   destructive),
# * the closed named output model as its return type where the served shape is
#   a configuration read that stays a read,
# * the SDK confirmation gate (``guard_destructive``) for every destructive
#   operation, so an unconfirmed call is refused before the client runs.
#
# The tool names are the served names the fleet contract already knows
# (``dockerhub_<operation>`` / ``dockerhub_registry_<operation>``), so every
# consumer sees the same surface.

from typing import Annotated, Any

from fastmcp import Context, FastMCP
from fastmcp.dependencies import Depends
from pydantic import Field
from scion_sdk.mcp.concurrency import run_blocking
from scion_sdk.mcp.destructive import guard_destructive
from scion_sdk.mcp.method_tools import GATED_TAG, GRANULAR_TAG, OPERATION_TAG

from dockerhub_api.closed_views import OrgSettingsView, ScimServiceProviderConfigView
from dockerhub_api.mcp import get_hub_client, get_registry_client

#: Every served tool carries the fleet operation tags, generated or hand.
_TAGS = {GRANULAR_TAG, OPERATION_TAG, GATED_TAG}

#: A provably clean read: served read-only, no gate.
_READ_ONLY = {"readOnlyHint": True, "destructiveHint": False}
#: A destructive operation: a write, or a read whose payload could hold a
#: secret-capable value. Served destructive and NOT read-only — read-only and
#: destructive together say nothing — and gated: the call is refused unless
#: the live caller confirmed.
_WRITE = {"readOnlyHint": False, "destructiveHint": True}

_CONFIRM_DESCRIPTION = (
    "Explicitly confirm this destructive operation. Needed only when the "
    "client cannot answer a confirmation prompt."
)


def register_hand_served_tools(mcp: FastMCP) -> None:
    """Register the hand-served tools with their effects and closed models."""

    # Row CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R008: a configuration read;
    # served read-only with the closed named model
    # ScimServiceProviderConfigView.
    @mcp.tool(
        tags={"scim", *_TAGS},
        annotations=_READ_ONLY,
    )
    async def dockerhub_get_scim_service_provider_config(
        client=Depends(get_hub_client),
    ) -> ScimServiceProviderConfigView:
        """Get the SCIM ServiceProviderConfig.

        The served shape is the closed allowlist view
        ``ScimServiceProviderConfigView``; a new upstream field cannot leak
        through.
        """
        envelope = await run_blocking(client._get_scim_service_provider_config)
        return ScimServiceProviderConfigView.from_upstream(envelope["data"])

    # Row CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R008: a configuration read;
    # served read-only with the closed named model OrgSettingsView.
    @mcp.tool(
        tags={"orgs", *_TAGS},
        annotations=_READ_ONLY,
    )
    async def dockerhub_get_org_settings(
        org: str = Field(description="Organization name."),
        client=Depends(get_hub_client),
    ) -> OrgSettingsView:
        """Get an organization's settings.

        The served shape is the closed allowlist view ``OrgSettingsView``; a
        new upstream field cannot leak through.
        """
        envelope = await run_blocking(client._get_org_settings, org)
        return OrgSettingsView.from_upstream(envelope["data"])

    # Row CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R008: value-bearing — the
    # resolved image config's Env and Labels are free-form and can hold a
    # secret-capable value, and the payload cannot be closed into fixed
    # fields — so the tool is destructive behind the confirmation gate and
    # returns the real content.
    @mcp.tool(
        tags={"registry_api", *_TAGS},
        annotations=_WRITE,
    )
    async def dockerhub_registry_get_config(
        ctx: Context,
        repo: str = Field(description="Repository, e.g. library/nginx."),
        reference: str = Field(description="Tag or digest to resolve."),
        confirm: Annotated[bool, Field(description=_CONFIRM_DESCRIPTION)] = False,
        client=Depends(get_registry_client),
    ) -> dict[str, Any]:
        """Fetch the resolved image's config blob (architecture/os/env/history).

        Destructive: the image config can carry a secret-capable value in its
        free-form Env and Labels, so the call is refused unless the live
        caller confirmed. The real content is returned.
        """
        refused = await guard_destructive(
            ctx,
            "get_config",
            {"repo": repo, "reference": reference},
            confirm=confirm,
        )
        if refused is not None:
            return refused
        return await run_blocking(client._get_config, repo, reference)

    # Row CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R008: value-bearing — with
    # include_config the summary embeds the image config, whose Env and
    # Labels can hold a secret-capable value — so the tool is destructive
    # behind the confirmation gate and returns the real content.
    @mcp.tool(
        tags={"registry_api", *_TAGS},
        annotations=_WRITE,
    )
    async def dockerhub_registry_inspect(
        ctx: Context,
        repo: str = Field(description="Repository, e.g. library/nginx."),
        reference: str = Field(description="Tag or digest to resolve."),
        include_config: bool = Field(
            default=False,
            description="Embed the resolved image config in the summary.",
        ),
        confirm: Annotated[bool, Field(description=_CONFIRM_DESCRIPTION)] = False,
        client=Depends(get_registry_client),
    ) -> dict[str, Any]:
        """``docker buildx imagetools inspect``-style summary of a reference.

        Destructive: with include_config the summary embeds the image config,
        whose Env and Labels can hold a secret-capable value, so the call is
        refused unless the live caller confirmed. The real content is
        returned.
        """
        refused = await guard_destructive(
            ctx,
            "inspect",
            {"repo": repo, "reference": reference, "include_config": include_config},
            confirm=confirm,
        )
        if refused is not None:
            return refused
        return await run_blocking(client._inspect, repo, reference, include_config)

    # Row CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R008: value-bearing — a blob
    # can be any registry payload (a config blob, an attestation, a layer),
    # which can hold a secret-capable value — so the tool is destructive
    # behind the confirmation gate and returns the real content.
    @mcp.tool(
        tags={"registry_api", *_TAGS},
        annotations=_WRITE,
    )
    async def dockerhub_registry_get_blob(
        ctx: Context,
        repo: str = Field(description="Repository, e.g. library/nginx."),
        digest: str = Field(description="Blob digest, e.g. sha256:..."),
        confirm: Annotated[bool, Field(description=_CONFIRM_DESCRIPTION)] = False,
        client=Depends(get_registry_client),
    ) -> dict[str, Any]:
        """``GET /v2/{repo}/blobs/{digest}`` — fetch a blob (config/attestation).

        Destructive: a blob can be any registry payload that can hold a
        secret-capable value, so the call is refused unless the live caller
        confirmed. The real content is returned.
        """
        refused = await guard_destructive(
            ctx,
            "get_blob",
            {"repo": repo, "digest": digest},
            confirm=confirm,
        )
        if refused is not None:
            return refused
        return await run_blocking(client._get_blob, repo, digest)
