# CONN-DOCKERHUB-API-CONNECTOR-CONTENT — Implementation plan

Governing spec: [spec.md](spec.md). Rows: [requirements.md](requirements.md).

## Summary

`pyproject.toml` declares `dockerhub-mcp` as the connector identity. `create_mcp_server` resolves the packaged content of `dockerhub_api` from it.

## Technical Context

- **Language/Version**: Python 3.14 (floor 3.12)
- **Primary Dependencies**: scion-sdk, fastmcp
- **Storage**: N/A; the connector stores nothing
- **Testing**: pytest; the proof level each row names
- **Target Platform**: Linux containers
- **Project Type**: connector (MCP server)
- **Performance Goals**: N/A
- **Constraints**: one tool per API operation; shared capabilities come from the SDK
- **Scale/Scope**: 2 rows

## Constitution Check

- One owner per concept: pass. The connector owns one external system's calls, mappings and tools only.
- Connectors depend on the SDK and are called through arbora: pass.
- No ratchets: pass. The rows add no suppression.

## Project Structure

```text
pyproject.toml  existing
```

## Phase 0: Research

No unknowns. Each row names the code it touches.

## Phase 1: Design

The rows are delivered in place; the design is the caller chain below.

## Phase 2: Task approach

`tasks.md` holds one task line per row, producer first.

## Complexity Tracking

None. The constitution check passed.

## Build contract

The repository pre-commit hooks apply: `ruff-format`, `connector-standard`, `secrets`, `tests-fast`. Each row names its proving test. No suppression and no duplicate implementation.

## Production caller chain

1. `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R001`: console_script dockerhub-mcp (scion_sdk.cli:serve L18) -> installed_connectors -> dockerhub_api/__init__.py::connector (L115) -> scion_sdk._connector_serve.build_server (L39), which serves the packaged skills, ontology and prompts.
2. `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R004`: arbora fleet.call -> dockerhub_create_access_token -> dockerhub_api/api/api_client_access_tokens.py::create_access_token -> dockerhub_api/secret_sink.py::OpenBaoSecretWriter.write.
3. `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R005`: arbora fleet.call -> dockerhub_create_org_access_token -> dockerhub_api/api/api_client_org_access_tokens.py::create_org_access_token -> dockerhub_api/secret_sink.py::OpenBaoSecretWriter.write.
4. `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R008`: MCP `prompts/list` -> `dockerhub_api/prompts/dockerhub-mcp-operator.json` served by the SDK from the package.
5. `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R009`: MCP `prompts/list` -> `dockerhub_api/prompts/dockerhub-mcp-organization-administrator.json` served by the SDK from the package.
6. `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R010`: MCP `prompts/list` -> `dockerhub_api/prompts/dockerhub-mcp-release-engineer.json` served by the SDK from the package.
7. `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R011`: MCP `prompts/list` -> `dockerhub_api/prompts/dockerhub-mcp-security-analyst.json` served by the SDK from the package.

## Cross-repo seams

none. The cited owner rows are library capabilities the connector calls in process; spec.md names them.
