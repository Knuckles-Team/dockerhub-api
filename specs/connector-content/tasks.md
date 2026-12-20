# CONN-DOCKERHUB-API-CONNECTOR-CONTENT — Implementation tasks

Governing spec: [spec.md](spec.md). Design: [plan.md](plan.md). Rows: [requirements.md](requirements.md).

Each task line reads `- [ ] T001 [P] [US1] <ID>-R012.4 description`. Order is producer first.

- [x] T001 [US1] CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R001 Default content.
- [x] T002 [US1] CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R002 Declare access contracts for the competency reads of dockerhub-api.
- [ ] T003 [US1] CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R003 Destructive operations use the SDK's one declaration and guard.
- [x] T004 [US1] CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R004 The minted access token is stored in OpenBao and never served.
- [x] T005 [US1] CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R005 The minted organization access token is stored in OpenBao and never served.
- [x] T006 [US1] CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R006 Serve the scion-sdk 0.16 line: move the pin, relock, and bind the test.
- [ ] T007 [US1] CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R007 Serve the surface through the package aggregator: keep the declaration module as the re-export, keep the served surface byte-identical and bind the differential test.
- [ ] T008 [US1] CONN-DOCKERHUB-API-CONNECTOR-CONTENT-R008 Every read tool returning configuration or credential-capable data has a closed named output model; value-bearing tools are destructive; every write tool is explicitly declared destructive: one verb-table mechanism at import time, closed views for the config reads, hand-served destructive value-bearing reads, and the enumeration table test.
