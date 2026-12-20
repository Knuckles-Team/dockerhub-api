# CONN-DOCKERHUB-API-CONNECTOR-CONTENT — Implementation plan

Governing spec: [spec.md](spec.md). Rows: [requirements.md](requirements.md).

## Summary

`pyproject.toml` declares `dockerhub-mcp` as the connector identity. `create_mcp_server` resolves the packaged content of `dockerhub_api` from it.

### Amendments

- 2026-12-19 — `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R008` (security wave S1): closed output models
  for the configuration reads and explicit effects for every served tool. One declared mechanism
  (`dockerhub_api/effects.py`: per-method verb table + `apply()` at package import) declares every
  write-verb method destructive through the SDK declaration; the two flagged configuration reads and
  the organization-settings read serve closed named allowlist models as hand-registered tools
  (`dockerhub_api/closed_views.py`, `dockerhub_api/mcp/hand_served.py`); the value-bearing registry
  reads that cannot be closed (`get_config`, `inspect` with config, `get_blob`) are hand-registered
  destructive behind the confirmation gate and return the real content. Proving test
  `tests/test_served_effects.py::test_every_served_tool_matches_the_effect_table`.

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

Owner: dockerhub-api owns the served effects and the closed response shapes; scion-sdk owns the declaration, the approval layer and the confirmation gate.

Cohesion: each module owns one concept — dockerhub_api/effects.py the served-surface verb and declaration mechanism, dockerhub_api/closed_views.py the closed allowlist response shapes, dockerhub_api/mcp/hand_served.py the tools the generated surface cannot serve, dockerhub_api/api/ the per-domain client operations.

Dependency direction: the connector depends on scion-sdk only — effects.py imports the SDK declaration and the three client classes, hand_served.py imports the closed views and the mcp client resolvers, and dockerhub_api/__init__.py applies the mechanism at package import; nothing in the connector imports the engine, medulla or arbora.

Interface depth: three modules, each with its call sites named by file — dockerhub_api/effects.py is applied from dockerhub_api/__init__.py; dockerhub_api/closed_views.py is consumed from dockerhub_api/mcp/hand_served.py; dockerhub_api/mcp/hand_served.py registers through dockerhub_api/mcp_server.py.

Special cases: the value-bearing GET reads (registry config, inspect with config, blob) cannot be closed into fixed fields and the generated surface can never serve a GET-verb method destructive, so their client methods are privatized and their tools hand-registered behind the confirmation gate; verify_immutable_tags is a POST write by its declared verb although its name says read; the SCIM changePassword descriptor is excluded from the allowlist because its field name is secret-shaped.

State: the mechanism holds no state — the verb table is module-level data applied once at package import and the closed views are stateless models built per call.

Environment: no new environment variable; the connector reads the existing DOCKERHUB_URL, DOCKERHUB_USERNAME, DOCKERHUB_TOKEN and OpenBao variables, and SCION_ALLOW_DESTRUCTIVE remains the operator's single override.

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

## Cross-repo seams

- PIPE-GATES-R014.17 -> CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R007: the connector-surface audit's declaration reader reads the package aggregator in dockerhub_api/connector_contracts.py; the contract document is contracts/surface-aggregator-read.md. The other cited owner rows are library capabilities the connector calls in process; spec.md names them.
