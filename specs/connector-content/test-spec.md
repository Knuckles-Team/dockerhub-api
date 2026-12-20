# CONN-DOCKERHUB-API-CONNECTOR-CONTENT — Test specification

Governing spec: [spec.md](spec.md).

| Test ID | Requirement | Proving test | Expected observation |
|---|---|---|---|
| T-001 | `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R001` | `tests/test_default_content_surfaces.py`, `tests/test_ontology_one_schema.py` | The listings include the packaged skills, ontology and prompts. |
| T-003 | `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R003` | `tests/test_destructive_declaration.py::test_declared_operations_are_destructive_tools_that_ask_first` | Each destructive served tool has `destructiveHint` true and a `confirm` argument and none has `allow_destructive`; a call without `confirm` sends no request, and `confirm=true` sends one. |

## Rows awaiting bound tests
- `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R002`: planned proof `tests/test_access_contracts.py::test_repository_and_tag_contracts`. Expected: The ttl parses into two contracts whose operations name registered tools and whose columns equal ontology property local names.. Refusal: A contract naming an unregistered tool or a column absent from dockerhub.ttl fails the test..
| T-004 | `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R004` | `tests/test_access_token_secret_sink.py::test_minted_token_goes_to_openbao_not_the_model` | The result holds `secret_ref` and `expires_at`; the token value appears in no tool result, call ledger entry or log record. |
| T-005 | `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R005` | `tests/test_access_token_secret_sink.py::test_minted_org_token_goes_to_openbao_not_the_model` | The result holds `secret_ref` and `expires_at`; the token value appears in no tool result, call ledger entry or log record. |
| T-008 | `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R008` | `tests/test_served_effects.py::test_every_served_tool_matches_the_effect_table` | Every served tool matches the explicit tool-to-effect table over ALL served tools; every destructive tool's Api method passes `is_declared_destructive`; the configuration reads serve closed named models with exactly their allowlisted fields; a fake upstream payload with an extra secret-like field is DROPPED; a write or value-bearing call is refused without confirmation. |

## Row test entries

- `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R006`: `tests/test_scion_0_16.py::test_the_scion_sdk_0_16_line_is_served` — parses pyproject.toml, asserts every scion-sdk requirement holds >=0.16.0,<0.17, reads uv.lock for a resolved 0.16.x scion-sdk, and imports the SDK RefusalError the served refusals ride on.
- `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R007`: `tests/test_surface_aggregator.py::test_the_served_surface_is_byte_identical` (planned): the served surface reads byte-identical through the declaration module alone and through the aggregator's reachable modules.
- `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R008`: `tests/test_served_effects.py::test_every_served_tool_matches_the_effect_table` — the explicit tool-to-effect table equals the served surface exactly, every destructive tool's Api method carries the explicit `@destructive_operation` declaration, the configuration reads serve closed named models with exactly their allowlisted fields and no secret-shaped field name, a runtime-minted extra upstream field is DROPPED by every modeled tool, and a write or value-bearing call is refused without confirmation.


## Failure modes

| Row | Invalid input | Missing dependency | Concurrency or race | Partial failure | Retry and idempotency | Timeout or limit | Authz boundary | Upgrade, migration, rollback |
|---|---|---|---|---|---|---|---|---|
| `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R006` | n/a: the row reads a manifest and a lock, it takes no input | n/a: the dependency set is fixed by pyproject.toml | n/a: resolution is single-threaded at build time | n/a: the manifest and the lock resolve whole or not at all | n/a: reading them is a pure read | n/a: no I/O beyond the local files | n/a: the row holds no credential | `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R006` (the bound test fails when a pin leaves the 0.16 line or the lock resolves another line) |
| `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R007` | `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R007` (a malformed aggregator re-export refuses at the reader, naming the module and the line). | `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R007` (the reader follows the aggregator's in-package imports; without the reachable modules it reads nothing rather than a partial surface). | n/a: the audit reads the package offline and holds no shared state. | n/a: the audit reads every reachable module in one run and reports all gaps at once. | n/a: the read is deterministic over the package content. | n/a: the read sets no limit and walks the package only. | n/a: the audit reads the package and holds no credentials. | n/a: the re-export is a module shape inside the package; a rollback restores the single-module declaration file. |
