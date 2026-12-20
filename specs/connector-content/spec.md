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
5. **Given** the connector is configured, **When** the behaviour of row `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R008` (closed output models and explicit effects) is exercised, **Then** every served tool matches the explicit tool-to-effect table, the configuration reads serve closed named models that drop a new upstream secret-like field, and every write and value-bearing tool is explicitly declared destructive and refused without confirmation.

### Edge Cases

- If `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R001` is not met, its proving test fails: default content.
- If `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R002` is not met, its proving test fails: declare access contracts for the competency reads of dockerhub-api.
- If `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R004` is not met, its proving test fails: The minted access token is stored in OpenBao and never served.
- If `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R005` is not met, its proving test fails: The minted organization access token is stored in OpenBao and never served.
- If `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R008` is not met, its proving test fails: every read tool returning configuration or credential-capable data has a closed named output model; value-bearing tools are destructive; every write tool is explicitly declared destructive.

## Requirements

- **FR-001**: Default content. Rows: `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R001`.
- **FR-002**: Declare access contracts for the competency reads of dockerhub-api. Rows: `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R002`.
- **FR-004**: The minted access token is stored in OpenBao and never served. Rows: `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R004`.
- **FR-005**: The minted organization access token is stored in OpenBao and never served. Rows: `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R005`.
- **FR-008**: Every read tool returning configuration or credential-capable data has a closed named output model; value-bearing tools are destructive; every write tool is explicitly declared destructive. Rows: `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R008`.

## Success Criteria

- **SC-001**: `resources/list` includes `skill://` and `ontology://`; `prompts/list` includes each packaged prompt. Rows: `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R001`.
- **SC-002**: Declare access contracts for the competency reads of dockerhub-api. Rows: `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R002`.
- **SC-004**: The result holds `secret_ref` and `expires_at`, never the token. Rows: `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R004`.
- **SC-005**: The result holds `secret_ref` and `expires_at`, never the organization token. Rows: `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R005`.
- **SC-008**: Every served tool matches the explicit tool-to-effect table over ALL served tools; the configuration reads serve closed named models with exactly their allowlisted fields; a fake upstream payload with an extra secret-like field is DROPPED; a write or value-bearing call is refused without confirmation. Rows: `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R008`.

## Assumptions

- The external system is reachable with operator-supplied credentials.
- The SDK and engine contracts the rows cite are at the floors declared in `pyproject.toml`.

## Cross-connector use cases

The connector's served classes join the fleet's graph through the access contracts in `dockerhub_api/ontology/access_contracts.ttl` and the connector ontology in `dockerhub_api/ontology/dockerhub.ttl`.

### CQ-1 Which Docker Hub image repositories back the fleet's container images?

- Join keys: `core:Repository` keyed by its `name` (the namespace/repository pair the served tools read) against the fleet's image records; the tag contract keys `infra:ContainerImage` by its tag name within the same repository.
- OWL: the repository access contract binds `da:repositoryAccess` to `core:Repository` with the `dh:name`, `infra:lastPushedAt` and `infra:pullCount` property bindings; the tag contract binds `da:tagAccess` to `infra:ContainerImage` with `dh:repository` and `dh:lastUpdated`.
- SHACL: the contract shapes constrain each binding to its served field (`data.results` records, `page` pagination, 300 s freshness), so a joined repository or tag missing its key field, or one staler than the freshness bound, fails the shape.
- UQL: match (r:`core:Repository`)-[:sourceId "dockerhub-api"]->(c) where c.pullCount and c.lastPushedAt are bound, return r.name, c.pullCount.

### CQ-2 Which tags does a fleet image repository carry, and how fresh are they?

- Join keys: the tag name within the repository (`dh:repository` plus the tag's `name`), the same pair the served tag tools read.
- OWL: `da:tagAccess` binds `infra:ContainerImage` with `dh:repository` (the owning repository) and `dh:lastUpdated` (the tag's last update), both reachable through the served `dockerhub_get_repository_tags` operation.
- SHACL: the tag shape requires the `dh:repository` and `dh:lastUpdated` bindings on every served tag record and rejects a record whose pagination window ran past the declared page size.
- UQL: match (t:`infra:ContainerImage`)-[:repository]->(r) where r.name = $repo, return t.name, t.lastUpdated order by t.lastUpdated desc.

### CQ-3 Which fleet automation identities hold Docker Hub access, and to which repositories?

- Join keys: the token `secret_ref` (`openbao://apps/dockerhub-mcp/...`) as the identity reference and the namespace as the repository join, since the served token tools never return a token value.
- OWL: the connector ontology declares `dh:AccessToken` with the `grantsAccessTo` and `inNamespace` object properties and the `scopes` and `permission` datatype properties, so a token joins the repositories it may reach without carrying a credential.
- SHACL: the shape forbids a served token record from holding any field shaped like a credential value and requires every token to carry its `secret_ref` and scope set.
- UQL: match (a:dh:AccessToken)-[:grantsAccessTo]->(r:`core:Repository`)-[:sourceId "dockerhub-api"]-[:inNamespace]->(n), return a.scopes, r.name, n.name.

## Traceability

| Label | Rows | Design section | Test ID | Evidence |
|---|---|---|---|---|
| FR-001 | `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R001` | [plan.md](plan.md) | T-001 | [test-spec.md](test-spec.md) |
| FR-002 | `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R002` | [plan.md](plan.md) | T-002 | [test-spec.md](test-spec.md) |
| FR-004 | `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R004` | [plan.md](plan.md) | T-004 | [test-spec.md](test-spec.md) |
| FR-005 | `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R005` | [plan.md](plan.md) | T-005 | [test-spec.md](test-spec.md) |
| FR-008 | `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R008` | [plan.md](plan.md) | T-008 | [test-spec.md](test-spec.md) |
