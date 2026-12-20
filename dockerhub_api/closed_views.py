# Closed, allowlisted response views for the configuration reads that stay
# reads.
#
# Row CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R008: every read tool returning
# configuration or credential-capable data has a closed named output model,
# built by picking an ALLOWLIST of fields from the upstream response, so a
# new upstream field cannot leak through a denylist. The kept fields' wire
# values are the upstream values unchanged.
#
# The upstream shapes are Docker Hub's own documented contracts:
# GET /v2/scim/2.0/ServiceProviderConfig returns the RFC 7644 section 4
# service capability descriptors (schemas, patch, bulk, filter, sort, etag,
# authenticationSchemes); GET /v2/orgs/{org}/settings returns the fixed
# restricted_images settings block. The changePassword capability descriptor
# is intentionally NOT in the SCIM allowlist: it names a password operation,
# and the provision flow the fleet contract serves consumes the other seven
# capability fields only.

from typing import Any

from pydantic import BaseModel, Field


def _pick(source: Any, name: str, default: Any) -> Any:
    """One allowlisted field of the upstream payload; others never enter."""
    if not isinstance(source, dict):
        return default
    value = source.get(name)
    return default if value is None else value


def _pick_list(source: Any, name: str) -> list[Any]:
    """One allowlisted list field; a non-list upstream value yields []."""
    value = _pick(source, name, [])
    if not isinstance(value, list):
        return []
    return list(value)


def _pick_dict(source: Any, name: str) -> dict[str, Any]:
    """One allowlisted mapping field; a non-mapping upstream value yields {}."""
    value = _pick(source, name, {})
    if not isinstance(value, dict):
        return {}
    return dict(value)


class RestrictedImagesView(BaseModel):
    """The restricted-images settings block, closed to three booleans."""

    enabled: bool = False
    allow_official_images: bool = False
    allow_verified_publishers: bool = False

    @classmethod
    def from_upstream(cls, payload: Any) -> "RestrictedImagesView":
        """Pick the allowlisted fields; every other upstream field drops."""
        return cls(
            enabled=_pick(payload, "enabled", False),
            allow_official_images=_pick(payload, "allow_official_images", False),
            allow_verified_publishers=_pick(
                payload, "allow_verified_publishers", False
            ),
        )


class OrgSettingsView(BaseModel):
    """The organization settings, closed to the one allowlisted block."""

    restricted_images: RestrictedImagesView = Field(
        default_factory=RestrictedImagesView
    )

    @classmethod
    def from_upstream(cls, payload: Any) -> "OrgSettingsView":
        """Pick the allowlisted fields; every other upstream field drops."""
        return cls(
            restricted_images=RestrictedImagesView.from_upstream(
                _pick(payload, "restricted_images", {})
            )
        )


class ScimServiceProviderConfigView(BaseModel):
    """The SCIM service provider configuration, closed to the seven
    allowlisted capability fields of RFC 7644 section 4.

    The kept fields are the tool's real function: they tell a SCIM client
    which provisioning capabilities the service supports (patch, bulk,
    filtered queries, sorted queries, etags, the authentication schemes,
    and the schema URIs). No kept field can carry a credential value.
    """

    schemas: list[Any] = Field(default_factory=list)
    patch: dict[str, Any] = Field(default_factory=dict)
    bulk: dict[str, Any] = Field(default_factory=dict)
    filter: dict[str, Any] = Field(default_factory=dict)
    sort: dict[str, Any] = Field(default_factory=dict)
    etag: dict[str, Any] = Field(default_factory=dict)
    authenticationSchemes: list[Any] = Field(default_factory=list)

    @classmethod
    def from_upstream(cls, payload: Any) -> "ScimServiceProviderConfigView":
        """Pick the allowlisted fields; every other upstream field drops."""
        return cls(
            schemas=_pick_list(payload, "schemas"),
            patch=_pick_dict(payload, "patch"),
            bulk=_pick_dict(payload, "bulk"),
            filter=_pick_dict(payload, "filter"),
            sort=_pick_dict(payload, "sort"),
            etag=_pick_dict(payload, "etag"),
            authenticationSchemes=_pick_list(payload, "authenticationSchemes"),
        )
