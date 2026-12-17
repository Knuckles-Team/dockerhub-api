# Docker Hub

[Pages](https://knuckles-team.github.io/dockerhub-api/) | [Canopy](https://knuckles-team.github.io/architecture/#repo=dockerhub-api) | [Organization](https://knuckles-team.github.io/)

[![PyPI](https://img.shields.io/pypi/v/dockerhub-api)](https://pypi.org/project/dockerhub-api/) [![License](https://img.shields.io/pypi/l/dockerhub-api)](LICENSE) [![CI](https://github.com/Knuckles-Team/dockerhub-api/actions/workflows/connector.yml/badge.svg)](https://github.com/Knuckles-Team/dockerhub-api/actions/workflows/connector.yml)

Browse Docker Hub repositories, tags and image vulnerabilities, and manage organisations, teams and access tokens.

## What you can ask

- Which tags does my organisation's api repository have, and when was each pushed?
- Which known vulnerabilities affect the latest tag of this image?
- Who is in my organisation, and which teams can write to this repository?

## Use it through Arbora

```bash
arbora plugin install --harness <harness>
```

`<harness>` is one of `claude-code`, `opencode`, `codex`, `grok`. Then ask your harness to find the tools: `find(intent="Docker Hub tools")`. Arbora serves this connector as the fleet server `dockerhub-api`.

If `find` does not list the tools, the connector is not enabled in your Arbora yet. Ask the operator of your Arbora to enable `dockerhub-api`, or start it yourself as below.

Without Arbora, install the package and start the server yourself:

```bash
pip install dockerhub-api
dockerhub-api --transport stdio
```

## Example

Lists the public repositories in the namespace; nothing is changed.

```python
act(
    op="fleet.call",
    params={
        "server": "dockerhub-api",
        "tool": "dockerhub_get_repositories",
        "arguments": {"namespace": "library"},
    },
)
```

## Tools by purpose

82 tools; 47 only read and change nothing. The last column names every tool that changes or removes data.

| Purpose | What you can do | Tools that change or remove data |
|---|---|---|
| Repositories and tags | List, check and create repositories, read their tags, and set or verify immutable-tag rules. | `dockerhub_create_repository`, `dockerhub_update_immutable_tags`, `dockerhub_verify_immutable_tags` |
| Registry images | Inspect manifests, platforms, digests and referrers, and read, upload or delete blobs and manifests directly in the registry. | `dockerhub_registry_complete_upload`, `dockerhub_registry_delete_blob`, `dockerhub_registry_delete_manifest`, `dockerhub_registry_mount_blob`, `dockerhub_registry_put_manifest`, `dockerhub_registry_start_upload`, `dockerhub_registry_upload_chunk` |
| Vulnerability scanning | Read CVEs, SBOMs, policy results and summaries for an image, and compare two images. | none |
| Organisation members | List, invite, update and remove members, resend or delete invites, export the member list and change organisation settings. | `dockerhub_bulk_invite`, `dockerhub_delete_invite`, `dockerhub_remove_org_member`, `dockerhub_resend_invite`, `dockerhub_update_org_member`, `dockerhub_update_org_settings` |
| Teams | Create, change and delete teams, manage their members and give a team access to a repository. | `dockerhub_add_group_member`, `dockerhub_assign_repository_group`, `dockerhub_create_group`, `dockerhub_delete_group`, `dockerhub_patch_group`, `dockerhub_remove_group_member`, `dockerhub_update_group` |
| Access tokens | List, create, update and delete personal and organisation access tokens. | `dockerhub_create_access_token`, `dockerhub_create_org_access_token`, `dockerhub_delete_access_token`, `dockerhub_delete_org_access_token`, `dockerhub_update_access_token`, `dockerhub_update_org_access_token` |
| Audit logs | Read the audit log and the list of audit actions for an account. | none |
| Single sign-on provisioning | Read and provision users and schemas through the SCIM interface. | `dockerhub_create_scim_user`, `dockerhub_replace_scim_user` |
| Sign-in and status | Log in, complete a two-factor login, mint a short-lived token, and see which identity and rate limit are in use. | `dockerhub_create_auth_token`, `dockerhub_login`, `dockerhub_two_factor_login` |
| Knowledge graph | Load the repositories of a namespace into the knowledge graph. | `dockerhub_ingest_repositories` |

## Settings

| Setting | Required | What it does |
|---|---|---|
| `DOCKER_HUB_USER` | no | Your Docker Hub user name; without credentials only public data can be read. |
| `DOCKER_HUB_TOKEN` | no | A Docker Hub personal access token used with the user name. |
| `DOCKERHUB_JWT` | no | A ready-made bearer token, used instead of the user name and token. |
| `DOCKERHUB_URL` | no | Base URL of the Docker Hub API, only needed to override the default. |

Transport, port, TLS profile and telemetry settings that every connector shares come from the SDK (`SCION_*` and `MCP_*`; see the scion-sdk documentation). Secrets are never written to logs.

## Development

```bash
scripts/bootstrap.sh
uv run pytest
```

Architecture and the full environment-variable reference are in [`docs/`](docs/).

## License

MIT. See [LICENSE](LICENSE).
