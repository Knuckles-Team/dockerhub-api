# Installation

## Requirements

- Python **3.11 – 3.14**
- A Docker Hub account plus a credential: account password, personal access token
  (`dckr_pat_*`), or organization access token.

## From PyPI

```bash
pip install dockerhub-api              # API client only
pip install "dockerhub-api[mcp]"       # + MCP server
pip install "dockerhub-api[all]"       # everything
```

## From source

```bash
git clone https://github.com/Knuckles-Team/dockerhub-api.git
cd dockerhub-api
pip install -e .[all]
```

## Docker image

```bash
docker pull example/dockerhub-api@sha256:<digest>
docker run --rm -e DOCKERHUB_USERNAME=youruser -e DOCKERHUB_TOKEN=dckr_pat_xxx \
  -e TRANSPORT=streamable-http -p 8000:8000 example/dockerhub-api@sha256:<digest>
```

## Configuration

Copy `.env.example` to `.env` and fill in the operator's values:

| Variable | Default | Purpose |
|---|---|---|
| `DOCKERHUB_URL` | `https://hub.docker.com` | API base URL |
| `DOCKER_HUB_USER` | — | Identifier (username or org) for token exchange; the primary name, matching the official Docker Hub CLI |
| `DOCKER_HUB_TOKEN` | — | Secret: password, PAT `dckr_pat_*`, or org access token; the primary name |
| `DOCKERHUB_USERNAME` | — | Alias of `DOCKER_HUB_USER` |
| `DOCKERHUB_TOKEN` | — | Alias of `DOCKER_HUB_TOKEN` |
| `DOCKER_REGISTRY_URL` | `https://registry-1.docker.io` | Registry v2 API base URL |
| `DOCKER_REGISTRY_AUTH_URL` | `https://auth.docker.io/token` | Registry token service address |
| `DOCKER_SCOUT_URL` | `https://api.scout.docker.com` | Docker Scout API base URL |
| `DOCKERHUB_JWT` | — | Optional pre-minted bearer (skips the exchange) |
| `DOCKERHUB_TLS_PROFILE` | `system` | TLS verification |
| `AUTHTOOL` … `ADMINTOOL` | `True` | Per-module MCP tool toggles |

## Verify

```bash
dockerhub-mcp --help
dockerhub-agent --help
python -m dockerhub_api.mcp_server --help
```
