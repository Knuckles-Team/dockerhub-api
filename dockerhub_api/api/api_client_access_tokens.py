"""Personal access token endpoints (``/v2/access-tokens``).

CONCEPT:DH-OS.identity.jwt-auth-lifecycle-endpoint — JWT auth lifecycle (PAT management).
"""

from typing import Any

from scion_sdk.mcp.destructive import destructive_operation

from dockerhub_api.api.api_client_base import DockerHubApiBase
from dockerhub_api.dockerhub_input_models import (
    AccessTokenCreateModel,
    AccessTokenListModel,
    AccessTokenModel,
    AccessTokenPatchModel,
)
from dockerhub_api.dockerhub_response_models import (
    AccessToken,
    AccessTokenPage,
    validate_lenient,
)
from dockerhub_api.secret_sink import SecretSinkError


class DockerHubApiAccessTokens(DockerHubApiBase):
    """CRUD for personal access tokens."""

    def get_access_tokens(
        self, page: int | None = None, page_size: int | None = None
    ) -> dict[str, Any]:
        """List the personal access tokens of the authenticated user."""
        model = AccessTokenListModel(page=page, page_size=page_size)
        envelope = self._request(
            "GET", "/v2/access-tokens", params=model.api_parameters
        )
        envelope["data"] = validate_lenient(AccessTokenPage, envelope["data"])
        return envelope

    # Row CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R008: a write (POST) that also
    # mints a credential — declared destructive, served destructive and gated.
    def create_access_token(
        self, token_label: str, scopes: list[str]
    ) -> dict[str, Any]:
        """Create a personal access token and store it in OpenBao.

        Valid scopes: ``repo:admin``, ``repo:write``, ``repo:read``,
        ``repo:public_read``. The plaintext token is returned by Docker Hub
        once; it is written to OpenBao under the connector's apps path and
        never returned. The result carries ``secret_ref`` and ``expires_at``.
        """
        model = AccessTokenCreateModel(token_label=token_label, scopes=scopes)
        writer = self._secret_writer()
        envelope = self._request("POST", "/v2/access-tokens", json=model.payload)
        data = envelope.get("data") or {}
        token = data.get("token")
        uuid = data.get("uuid")
        if not token or not uuid:
            raise SecretSinkError("Docker Hub returned no token to store")
        try:
            secret_ref = writer.write(f"access-tokens/{uuid}", token)
        except SecretSinkError:
            # The token is shown once; without a stored copy it is useless, so revoke it.
            self._request("DELETE", f"/v2/access-tokens/{uuid}")
            raise
        return {
            "status_code": envelope.get("status_code"),
            "data": {
                "uuid": uuid,
                "token_label": data.get("token_label"),
                "scopes": data.get("scopes"),
                "secret_ref": secret_ref,
                "expires_at": data.get("expires_at"),
            },
            "secret_ref": secret_ref,
            "expires_at": data.get("expires_at"),
            "rate_limit": envelope.get("rate_limit"),
        }

    def get_access_token(self, uuid: str) -> dict[str, Any]:
        """Get one personal access token by UUID."""
        model = AccessTokenModel(uuid=uuid)
        envelope = self._request("GET", f"/v2/access-tokens/{model.uuid}")
        envelope["data"] = validate_lenient(AccessToken, envelope["data"])
        return envelope

    # Row CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R008: a write (PATCH);
    # declared destructive, served destructive and gated.
    def update_access_token(
        self,
        uuid: str,
        token_label: str | None = None,
        is_active: bool | None = None,
    ) -> dict[str, Any]:
        """Patch a personal access token's label and/or active state."""
        model = AccessTokenPatchModel(
            uuid=uuid, token_label=token_label, is_active=is_active
        )
        envelope = self._request(
            "PATCH", f"/v2/access-tokens/{model.uuid}", json=model.payload
        )
        envelope["data"] = validate_lenient(AccessToken, envelope["data"])
        return envelope

    # Row CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R008: a write (DELETE);
    # declared destructive, served destructive and gated.
    @destructive_operation
    def delete_access_token(self, uuid: str) -> dict[str, Any]:
        """Delete a personal access token. Destructive — gated."""
        model = AccessTokenModel(uuid=uuid)
        return self._request("DELETE", f"/v2/access-tokens/{model.uuid}")
