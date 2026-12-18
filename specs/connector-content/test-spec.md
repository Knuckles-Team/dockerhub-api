# CONN-DOCKERHUB-API-CONNECTOR-CONTENT — Test specification

Governing spec: [spec.md](spec.md).

| Test ID | Requirement | Proving test | Expected observation |
|---|---|---|---|
| T-001 | `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R001` | `tests/test_default_content_surfaces.py`, `tests/test_ontology_one_schema.py` | The listings include the packaged skills, ontology and prompts. |
| T-003 | `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R003` | `tests/test_destructive_declaration.py::test_declared_operations_are_destructive_tools_that_ask_first` | Each destructive served tool has `destructiveHint` true and a `confirm` argument and none has `allow_destructive`; a call without an approval sends no request, an approval for other arguments is refused `approval_unbound`, a spent approval is refused `approval_spent`, and an approved call with `confirm=true` sends one; `tests/test_destructive_declaration.py::test_an_approval_is_bound_to_its_call_and_spent_once` proves the binding. |

## Rows awaiting bound tests
- `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R002`: planned proof `tests/test_access_contracts.py::test_repository_and_tag_contracts`. Expected: The ttl parses into two contracts whose operations name registered tools and whose columns equal ontology property local names.. Refusal: A contract naming an unregistered tool or a column absent from dockerhub.ttl fails the test..
| T-004 | `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R004` | `tests/test_access_token_secret_sink.py::test_minted_token_goes_to_openbao_not_the_model` | The result holds `secret_ref` and `expires_at`; the token value appears in no tool result, call ledger entry or log record. |
| T-005 | `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R005` | `tests/test_access_token_secret_sink.py::test_minted_org_token_goes_to_openbao_not_the_model` | The result holds `secret_ref` and `expires_at`; the token value appears in no tool result, call ledger entry or log record. |
| T-006 | `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R008` | `tests/test_agent_rows.py` | The prompt `dockerhub-mcp-operator` has exactly one row and the row names only tools the prompt holds. |
| T-007 | `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R009` | `tests/test_agent_rows.py` | The prompt `dockerhub-mcp-organization-administrator` has exactly one row and the row names only tools the prompt holds. |
| T-008 | `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R010` | `tests/test_agent_rows.py` | The prompt `dockerhub-mcp-release-engineer` has exactly one row and the row names only tools the prompt holds. |
| T-009 | `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R011` | `tests/test_agent_rows.py` | The prompt `dockerhub-mcp-security-analyst` has exactly one row and the row names only tools the prompt holds. |
| T-010 | `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R012` | `tests/test_connector_declaration.py::test_the_declaration_names_only_what_the_connector_serves` | Test: every named tool and parameter is served. |

## Row test entries

- `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R006`: `tests/test_scion_sdk_served.py::test_the_installed_scion_sdk_satisfies_every_declared_requirement` — reads every scion-sdk requirement from pyproject.toml, asserts the installed scion-sdk satisfies each, and drives the SDK RefusalError the served refusals ride on.
- `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R007`: `tests/test_surface_aggregator.py::test_the_served_surface_is_byte_identical` (planned): the served surface reads byte-identical through the declaration module alone and through the aggregator's reachable modules.
- `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R012`: `tests/test_tool_effects.py::test_every_served_tool_states_read_only_destructive_or_an_effect` — builds the real server and asserts every tool states its effect.


## Failure modes

| Row | Invalid input | Missing dependency | Concurrency or race | Partial failure | Retry and idempotency | Timeout or limit | Authz boundary | Upgrade, migration, rollback |
|---|---|---|---|---|---|---|---|---|
| `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R006` | n/a: the row reads a manifest and the installed distribution, it takes no input | n/a: the dependency set is fixed by pyproject.toml | n/a: resolution is single-threaded at build time | n/a: an unsatisfied requirement fails the bound test whole | n/a: reading them is a pure read | n/a: no I/O beyond the local files | n/a: the row holds no credential | `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R006` (the bound test fails when the installed scion-sdk leaves a declared range) |
| `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R007` | `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R007` (a malformed aggregator re-export refuses at the reader, naming the module and the line). | `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R007` (the reader follows the aggregator's in-package imports; without the reachable modules it reads nothing rather than a partial surface). | n/a: the audit reads the package offline and holds no shared state. | n/a: the audit reads every reachable module in one run and reports all gaps at once. | n/a: the read is deterministic over the package content. | n/a: the read sets no limit and walks the package only. | n/a: the audit reads the package and holds no credentials. | n/a: the re-export is a module shape inside the package; a rollback restores the single-module declaration file. |
| `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R008` | n/a: the declaration is authored code | n/a: it needs only the SDK | n/a: read once at start | n/a: built whole | n/a: deterministic | n/a: bounded | n/a: it gates certification only | n/a: older SDKs never import the module |
| `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R013` | `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R013` (a served tool that states no effect fails the proving test) | n/a: the row declares a static table; it holds no runtime state | n/a: the row declares a static table; it holds no runtime state | n/a: the declaration and the served tools are read together by the proving test | n/a: reading a declaration is repeatable | n/a: the row sets no limit | `CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R013` (the effect declaration is what the caller's approval rules read) | n/a: removing the row restores the prior declaration |
