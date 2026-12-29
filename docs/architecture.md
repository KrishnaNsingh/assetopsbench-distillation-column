# Runtime and package design

One native Harbor task covers three independent shift decisions. Each trial gets all three shifts, one artifact and one binary outcome. This matches the proposal and makes unsupported certainty observable alongside correct diagnosis. Grade each shift separately for diagnostics. The target directory is `tasks/condition-monitoring/ethanol-purity-alarm`. The family slug is a local directory choice. The metadata uses **Condition monitoring and diagnosis**, the published family name. The upstream validator requires a nonempty family string. [Coverage vocabulary](https://github.com/ibm-foundation/AssetOpsBench/blob/0b73f2ec39731d33e78cf61139af5dc46b5afc85/docs/public-coverage.md) · [Validator](https://github.com/ibm-foundation/AssetOpsBench/blob/0b73f2ec39731d33e78cf61139af5dc46b5afc85/scripts/scenario_review/validate.py)

## Fixture build in revision 1.0

Run `scripts.generate_fixtures` on the development host. It stages CSV and JSON in a sibling temporary directory. `scripts.validate_fixtures` reads those files back, resolves references and independently tests the evidence available in each shift. Publication uses a directory rename after validation. `--check` regenerates for comparison. Only the nine evidence files belong in `environment/data/`. Future observations used by tests exist only in test memory or temporary development directories. The Phase 3 verifier reads an immutable copy under task-level `tests/reference/` and checks the nine reviewed digests. The structural answer schema sits at `environment/answer.schema.json`, outside the evidence directory. The [verifier design](verifier-design.md) describes the local implementation. The diagram below shows the eventual trial.

## Runtime boundary

AssetOpsBench places specialist tools under `src/servers` and database provisioning under `src/couchdb`. The base image serves lightweight tools and the scientific images isolate TSFM dependencies. Harbor owns trial orchestration, artifact transfer and grading. The optional Stirrup adapter lives in `agents/stirrup_agent`. The scenario catalogue, runtime images and separately reviewed task packages serve different purposes. Terminus-2 and Stirrup can consume the same deliverable. This task uses ordinary file and shell tools. [Runtime](https://github.com/ibm-foundation/AssetOpsBench/blob/0b73f2ec39731d33e78cf61139af5dc46b5afc85/docs/harbor-runtime.md) · [Paper](https://arxiv.org/abs/2506.03828)

```mermaid
flowchart LR
  D[Versioned synthetic records] --> A[Agent environment]
  I[Operator instruction] --> A
  A --> O["/app/output/answer.json"]
  O --> V[Fresh offline verifier]
  R[Trusted fixture copy and decision rules] --> V
  V --> B[Binary Harbor reward]
  V --> G[Per-case diagnostics]
```

At build time only the contents of `environment/` enter the agent image. Package the evidence under `/app/data`. Create `/app/output` for the agent. In oracle trials Harbor invokes `solution/solve.sh`; normal agent trials must not receive that directory. Build the verifier solely from task-level `tests/`, with preinstalled checks under `/tests` and the artifact parent created. At grading time read only the named answer as data, recompute from a trusted copy, and write `/logs/verifier/reward.txt`. Keep the grader, answers, docs with review notes, credentials and repository checkout outside the agent image. Deny network in both task environments. Any later model-provider connectivity requires a review of harness-specific access. Pin image digests at integration. Test for ambient file leakage, mounts, network and reset across trials. Public release of reference material needs a separate decision because the source may be discoverable outside the container.

## Existing MCP services

The IoT server can list assets and sensors and page time-ordered readings through `history`. It uses asset and telemetry CouchDB databases. Sample JSON rows have an asset ID, timestamp and sensor-value fields. The bundled chiller, pump and motor samples do not supply this column's records. Using IoT would require trial-scoped seeding, joining the telemetry row to a stable evidence ID, retaining availability time, and mapping its half-open query interval to the task's closed alarm window. Even then, the task would need local records for assays, availability, independent checks, specifications and the decision cutoff. Generic time-series statistics cannot establish assay provenance. [Service reference](https://github.com/ibm-foundation/AssetOpsBench/blob/0b73f2ec39731d33e78cf61139af5dc46b5afc85/docs/mcp-servers.md) · [IoT implementation](https://github.com/ibm-foundation/AssetOpsBench/blob/0b73f2ec39731d33e78cf61139af5dc46b5afc85/src/servers/iot/main.py) · [Sample records](https://github.com/ibm-foundation/AssetOpsBench/blob/0b73f2ec39731d33e78cf61139af5dc46b5afc85/src/couchdb/scenarios_data/shared/iot/chiller_6.json)

Use local CSV/JSON for the first implementation. This keeps lab, meter and telemetry evidence on one replay clock and permits a reproducible offline investigation. The trade-off is that this task provides no evidence of MCP invocation or pagination skill. If reviewers later require that skill, reuse the existing IoT service with a task-owned Compose sidecar, health checks, per-trial state and credentials confined to the backend. WO writes, failure-mode catalogues, vibration analysis and TSFM inference do not provide independent DC-01 evidence. A custom server or runtime extension adds no required capability here.

## Packaging references

The primary example is DhavalRepo18/assetopsbench-synthetic-workflow-smoke at `e0ca6577900fbad91eaa20d44b28effc197427eb`, directory `tasks/synthetic/arithmetic-control`. Its manifest uses schema 1.4, selects the output directory as an artifact and configures a separate offline verifier. Its image layout and reward entry point match the contribution lane. Its arithmetic serves only as an integration control. [Pinned task](https://github.com/DhavalRepo18/assetopsbench-synthetic-workflow-smoke/tree/e0ca6577900fbad91eaa20d44b28effc197427eb/tasks/synthetic/arithmetic-control)

Harbor's own `examples/tasks/separate-verifier-environment` demonstrates an ambient file remaining in the agent container. Reuse that isolation test idea. That example declares schema 1.3 and a prebuilt image. AssetOpsBench's pinned schema 1.4 and source-built image rules govern this task. [Pinned example](https://github.com/harbor-framework/harbor/tree/40e942491c849dadf9316b6e8ea66e7735ab33ad/examples/tasks/separate-verifier-environment) · [Harbor overview](https://docs.harborframework.com/tasks/overview)
