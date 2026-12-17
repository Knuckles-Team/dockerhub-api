# CONN-DOCKERHUB-API-CONNECTOR-CONTENT — The connector serves its packaged content

Part: conn.infra.dockerhub-api — dockerhub-api

Owner: dockerhub-api. Cross-repo IDs: `SCION-CONNECTOR-CONTROL-R071`, `SCION-CONNECTOR-CONTROL-R073`.

## Purpose and user stories

The `dockerhub-mcp` server serves its packaged skills, prompts and ontology to any client, with no wiring of its own.

## Why a new spec

The specs of this repository were read; none owns this capability. This spec states it for this connector only.

## Scope and interfaces

In scope: the rows of [requirements.md](requirements.md). Out of scope: the SDK modules and the engine, which own the shared capabilities.

## User Scenarios & Testing

### User Story 1 - The connector serves its packaged content (Priority: P1)

The `dockerhub-mcp` server serves its packaged skills, prompts and ontology to any client, with no wiring of its own.

**Acceptance Scenarios**:

1. **Given** the connector is configured, **When** the behaviour of row `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R001` (default content) is exercised, **Then** `resources/list` includes `skill://` and `ontology://`; `prompts/list` includes each packaged prompt.
2. **Given** the connector is configured, **When** the behaviour of row `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R002` (declare access contracts for the competency reads of dockerhub-api) is exercised, **Then** declare access contracts for the competency reads of dockerhub-api.
3. **Given** OpenBao is configured, **When** the behaviour of row `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R004` is exercised, **Then** the result holds `secret_ref` and `expires_at` and never the token value.
4. **Given** OpenBao is configured, **When** the behaviour of row `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R005` is exercised, **Then** the result holds `secret_ref` and `expires_at` and never the organization token value.

### Edge Cases

- If `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R001` is not met, its proving test fails: default content.
- If `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R002` is not met, its proving test fails: declare access contracts for the competency reads of dockerhub-api.
- If `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R004` is not met, its proving test fails: The minted access token is stored in OpenBao and never served.
- If `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R005` is not met, its proving test fails: The minted organization access token is stored in OpenBao and never served.

## Requirements

- **FR-001**: Default content. Rows: `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R001`.
- **FR-002**: Declare access contracts for the competency reads of dockerhub-api. Rows: `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R002`.
- **FR-004**: The minted access token is stored in OpenBao and never served. Rows: `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R004`.
- **FR-005**: The minted organization access token is stored in OpenBao and never served. Rows: `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R005`.
- **FR-006**: Docker Hub operator agent. Rows: `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R008`.
- **FR-007**: Docker Hub organization administrator agent. Rows: `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R009`.
- **FR-008**: Docker Hub release engineer agent. Rows: `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R010`.
- **FR-009**: Docker Hub security analyst agent. Rows: `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R011`.

## Success Criteria

- **SC-001**: `resources/list` includes `skill://` and `ontology://`; `prompts/list` includes each packaged prompt. Rows: `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R001`.
- **SC-002**: Declare access contracts for the competency reads of dockerhub-api. Rows: `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R002`.
- **SC-004**: The result holds `secret_ref` and `expires_at`, never the token. Rows: `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R004`.
- **SC-005**: The result holds `secret_ref` and `expires_at`, never the organization token. Rows: `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R005`.
- **SC-006**: The prompt `dockerhub-mcp-operator` is named by exactly one row that states its outcome, tools, changes, approvals and refusals. Rows: `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R008`.
- **SC-007**: The prompt `dockerhub-mcp-organization-administrator` is named by exactly one row that states its outcome, tools, changes, approvals and refusals. Rows: `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R009`.
- **SC-008**: The prompt `dockerhub-mcp-release-engineer` is named by exactly one row that states its outcome, tools, changes, approvals and refusals. Rows: `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R010`.
- **SC-009**: The prompt `dockerhub-mcp-security-analyst` is named by exactly one row that states its outcome, tools, changes, approvals and refusals. Rows: `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R011`.

## Assumptions

- The external system is reachable with operator-supplied credentials.
- The SDK and engine contracts the rows cite are at the floors declared in `pyproject.toml`.

## Traceability

| Label | Rows | Design section | Test ID | Evidence |
|---|---|---|---|---|
| FR-001 | `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R001` | [plan.md](plan.md) | T-001 | [test-spec.md](test-spec.md) |
| FR-002 | `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R002` | [plan.md](plan.md) | T-002 | [test-spec.md](test-spec.md) |
| FR-004 | `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R004` | [plan.md](plan.md) | T-004 | [test-spec.md](test-spec.md) |
| FR-005 | `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R005` | [plan.md](plan.md) | T-005 | [test-spec.md](test-spec.md) |
| FR-006 | `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R008` | [plan.md](plan.md) | T-006 | [test-spec.md](test-spec.md) |
| FR-007 | `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R009` | [plan.md](plan.md) | T-007 | [test-spec.md](test-spec.md) |
| FR-008 | `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R010` | [plan.md](plan.md) | T-008 | [test-spec.md](test-spec.md) |
| FR-009 | `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R011` | [plan.md](plan.md) | T-009 | [test-spec.md](test-spec.md) |
