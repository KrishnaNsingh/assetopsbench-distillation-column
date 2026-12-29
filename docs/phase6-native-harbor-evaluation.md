# Phase 6 native Harbor evaluation

**GO for Phase 7 planning.** All five Oracle trials scored 1 and all five No-op trials scored 0 through the standalone Harbor CLI and its separate Docker verifier. All ten trial result files recorded completed verification, zero infrastructure exceptions and the expected binary rewards. The first pair served as diagnostics and counted toward the five pairs. No task change or rerun was needed. This internal repetition target measures benchmark infrastructure. Optional model evaluation requires its own authorization and budget.

## Environment and candidate

Windows NT 10.0.26300, Docker Desktop 4.103.0, Engine 29.10.2, desktop-linux context, Linux/amd64 containers, WSL 2, uv 0.14.0, host Python 3.12.16, standalone Harbor 0.25.0, task schema 1.4. The native Windows CLI completed all trials. Each agent had the existing 600-second limit and each verifier had 120 seconds. Harbor used the existing source-built agent and verifier definitions and its egress-control sidecar. Run one included the sidecar build. Later runs permitted image-cache reuse. No external model or upload was used.

The upstream main revision inspected was `0b73f2ec39731d33e78cf61139af5dc46b5afc85`, with the same host Harbor pin. Both maintainer comments and the pinned synthetic example manifest were accessible through GitHub's API or raw content. Installed CLI help confirmed the built-in names `oracle` and `nop`. Installed artifact-handler code was used to interpret behavior in this version. [Maintainer scope](https://github.com/ibm-foundation/AssetOpsBench/issues/707#issuecomment-8013009514) · [Evidence controls](https://github.com/ibm-foundation/AssetOpsBench/issues/707#issuecomment-7724233765) · [Contribution guide](https://github.com/ibm-foundation/AssetOpsBench/blob/0b73f2ec39731d33e78cf61139af5dc46b5afc85/docs/scenario-contributions/README.md) · [Authoring guide](https://github.com/ibm-foundation/AssetOpsBench/blob/0b73f2ec39731d33e78cf61139af5dc46b5afc85/docs/scenario-contributions/authoring.md) · [Example](https://github.com/DhavalRepo18/assetopsbench-synthetic-workflow-smoke/tree/e0ca6577900fbad91eaa20d44b28effc197427eb/tasks/synthetic/arithmetic-control) · [Verifier](https://docs.harborframework.com/tasks/verifier) · [Artifacts](https://docs.harborframework.com/tasks/artifacts)

The Phase 5 reconstruction helper staged the candidate in a disposable repository and checked it out beneath `output/native-phase6-01/checkout`. The 32 task files include only the task documents, manifest, public and private package inputs and oracle. Both shell entry points had LF and 100755 index modes in that repository. Both sets of nine evidence digests matched the approved record. The validator counted 78 synthetic records for dataset revision 1.0. The checkout compared cleanly against the disposable index after execution. The source package is independent of the host development environment and pre-existing output.

| Identifier | Value |
| --- | --- |
| Candidate Git task subtree | `4954749d8827d0f7ec5a22ac49f4529006b71c79` |
| Disposable full source tree, including development support files | `80994d4f5d07ce81b5e9da37a92eba67784b01d2` |
| Harbor task checksum in all ten native results | `a20635ab233a5c12339252c548ef51e3518219786266be7e9835b403a4426815` |
| Reviewed Oracle answer SHA-256 | `536c2e93a3803b89a3e13c107cf896136803549538d53d387ad0ab230efd6c0e` |

The real repository's HEAD changed externally from `a172c533f7b5b1437d8a2ba1adcf06857bafb779` at initial inspection to `d98ccf552e00f884afcc68ee5984733601bb5582` during evaluation. At the later inspection the nine public files were tracked and both shell entry points still had mode 100644. Evaluation used the isolated checkout throughout. Neither HEAD is presented as an evaluated release commit.

## Native trial results

All times below are UTC on 2026-12-29. Durations are seconds derived from native trial timestamps. Total includes other lifecycle overhead. Job names also identify the directories containing the original native results. For every Oracle row, the artifact was present, had the reviewed digest above and the verifier reported `graded`. For every No-op row, the collected directory was empty and the verifier reported `missing_answer`. All expected and observed rewards agree.

| Job | Start UTC | End UTC | Setup | Agent | Verification | Total | Expected | Actual |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| oracle-01 | 10:36:21.217 | 10:37:29.201 | 42.727 | 2.065 | 16.417 | 67.985 | 1 | 1 |
| nop-01 | 10:37:58.495 | 10:38:29.960 | 8.188 | 0.002 | 16.610 | 31.465 | 0 | 0 |
| oracle-02 | 10:38:34.116 | 10:39:06.565 | 8.209 | 1.984 | 15.997 | 32.449 | 1 | 1 |
| nop-02 | 10:39:10.330 | 10:39:40.233 | 8.005 | 0.002 | 15.839 | 29.903 | 0 | 0 |
| oracle-03 | 10:39:44.139 | 10:40:16.544 | 8.062 | 1.927 | 16.111 | 32.405 | 1 | 1 |
| nop-03 | 10:40:20.296 | 10:40:50.552 | 8.144 | 0.004 | 15.893 | 30.255 | 0 | 0 |
| oracle-04 | 10:40:53.963 | 10:41:25.128 | 8.073 | 1.638 | 15.434 | 31.165 | 1 | 1 |
| nop-04 | 10:41:28.648 | 10:41:57.841 | 7.781 | 0.003 | 15.250 | 29.193 | 0 | 0 |
| oracle-05 | 10:42:01.445 | 10:42:33.337 | 7.937 | 1.865 | 15.834 | 31.892 | 1 | 1 |
| nop-05 | 10:42:36.866 | 10:43:07.332 | 8.042 | 0.003 | 16.059 | 30.466 | 0 | 0 |

| Job | Native job UUID | Native trial UUID | Trial directory suffix |
| --- | --- | --- | --- |
| oracle-01 | 3f1726c6-1ca8-4557-9c33-daf409f685eb | 91757060-1d8e-404a-bd29-299c8512d994 | CF9rUZE |
| nop-01 | 628a1ce9-4ba2-4b18-a335-fd7b99d77718 | de19c514-3608-4d44-814c-7242b77e034f | 23qN5nX |
| oracle-02 | 44d6aec0-47ea-4e74-a52a-bccdd22cc75e | 8027b6d8-380d-499f-9aff-5ac754ba1dc7 | Cbq9QMn |
| nop-02 | a6b41fea-7f00-4462-a2c6-c1685495a50b | f7b12c95-c370-4f0c-b940-cd990d746059 | VzkQgzF |
| oracle-03 | 3f37b63c-7a3f-44ad-8a17-ff75c0e6d831 | b6eff8ed-cf2c-4799-827d-fd1625e0de7c | S2n3ucs |
| nop-03 | e06ee394-7b2a-4927-9ff3-40915002583c | e3989ea8-6a86-4288-a627-159cfddf2f60 | ArBCgtZ |
| oracle-04 | f5d6c942-61cd-4bcc-8eb8-5d77dac21780 | 398f7475-4a7d-4e04-8fd9-7e78f81e4eb6 | 9Wq9rzL |
| nop-04 | a7fc358d-6450-4fdf-8629-9acbd0661fb3 | 3040be3c-fc35-475d-a051-84035edb098c | 5gAmG6R |
| oracle-05 | 3bf0a3c9-9e7a-4eeb-a35d-cd997baf491b | fa9fd5c3-778c-48c5-9b6f-b5ad064b149e | CPfffBS |
| nop-05 | 88bb169d-7391-4724-8d79-a76461953290 | 6acec85e-1e53-4ab6-b441-0231ab9cf550 | KAMDbV2 |

Mean and median total trial duration were **39.179 s and 32.405 s** for Oracle, and **30.256 s and 30.255 s** for No-op. Oracle-01 spent 42.727 s in environment setup. Across ten attempts there were zero setup failures, timeouts, retries, artifact-transfer failures, unexpected rewards or unscored trials. A first-build log reported an image OS precheck skip before the new image was available. The job completed normally. An initial read-only container inspection used a project name without Harbor's role suffix and returned no containers. This affected observation coverage for the diagnostic pair only.

## Artifact transport and industrial results

The declared artifact is the directory `/app/output`. All ten collection manifests recorded a successful directory transfer to `artifacts/app/output`. The helper independently checked that each Oracle directory contained exactly one file, that every No-op directory was empty, and that the native reward file, trial result, job reward statistics and diagnostics agreed. The verifier's missing-answer result was reached in a normally completed trial on each No-op attempt.

All five collected Oracle answers exactly matched the reviewed bytes. In four later Oracle trials, live observations also measured the same SHA-256 inside both the source agent and receiving verifier. In the sampled containers the agent's answer had UID/GID 10001:10001, mode 0644. A transferred verifier copy had UID/GID 0:0, mode 0755. Transport preserved bytes while ownership and mode differed. The verifier parsed the answer as JSON. The first diagnostic pair has host artifacts and native result records only.

| Shift | Finding from native answer and cited evidence | Advisory action |
| --- | --- | --- |
| S-42 | Eligible sample 0.820, below 0.85. Observed gap 1.0 kmol/h. | Investigate process. |
| S-17 | Eligible sample 0.890, meets specification. Observed gap 5.0 kmol/h. FT-103 independently supported. | Verify identified meter. |
| S-68 | Historical sample excluded. Alarm-window quality unresolved. Observed gap 5.0 kmol/h. | Collect fresh sample. |

## Isolation and fresh state

Read-only live inspection covered 16 distinct main containers across the final eight trials. Their Docker mount inventories were empty. Agent and verifier had separate container IDs and their own network-sidecar namespace references. No developer output directory or shared reward volume appeared in those inventories. Native configuration specified no network. External connectivity was not actively probed.

Agent identity was UID 10001. The data directory was root-owned 0555, sampled telemetry root-owned 0444, and output analyst-owned 0755. Ordinary No-op observations found neither solution nor trusted tests. Oracle observations found the separately supplied solution and the generated answer. The sampled verifier had its own trusted files under `/tests`. Harbor created a writable local `/logs/verifier` directory inside some agent containers. The authoritative reward was generated in the separate verifier filesystem. The only declared task-output path transported was `/app/output`, in addition to Harbor's conventional artifacts directory. No agent-side reward-writing experiment was performed.

Five distinct Oracle outputs followed the reviewed digest and five interleaved No-op submissions were empty. Ten unique trial IDs, job IDs and result directories, plus the sampled distinct writable filesystems, support fresh state in both transition directions. Raw job files and read-only runtime observations are local under the ignored `output/native-phase6-01/` directory. The checks establish the observed execution boundary for these deterministic agents.

## Reproduction

Inspect the installed standalone CLI with `harbor --version`, `harbor --help`, and the `--help` option for `run`, `agent`, `task`, `trial` and `lint`. From the repository root in PowerShell, the equivalent standalone command used once per job was:

```powershell
$env:HARBOR_TELEMETRY = '0'
$w = 'output/native-phase6-01'
$t = "$w/checkout/tasks/condition-monitoring/ethanol-purity-alarm"
# Set $agent to oracle or nop and $job to the corresponding job name in table order.
harbor run -p $t -a $agent -e docker -k 1 -n 1 --jobs-dir "$w/jobs" --job-name $job --no-delete --quiet
```

The first pair counted toward the totals. Each invocation ran one attempt with concurrency one and default timeout multipliers. In this Docker backend, `--no-delete` still invokes Compose down by default and permits image reuse. Live inspection therefore ran during execution. The diagnostic observation process read only matching project container IDs, mount destinations, identity, path modes and artifact digests. No observation was required for the verifier to run.

To reconstruct a fresh checkout and reproduce all ten jobs, or independently check the existing ten results:

```powershell
.venv/Scripts/python -m scripts.evaluate_native output/native-phase6-repeat
.venv/Scripts/python -m scripts.evaluate_native output/native-phase6-01 --report-only
harbor lint --select ALL --json $t
.venv/Scripts/python -m scripts.generate_fixtures --check
.venv/Scripts/python -m scripts.validate_fixtures
.venv/Scripts/python -m pytest -q
.venv/Scripts/ruff check .
.venv/Scripts/ruff format --check .
$env:UV_CACHE_DIR = Join-Path $PWD '.tools/uv-cache'
$env:UV_PYTHON_INSTALL_DIR = Join-Path $PWD '.tools/python'
.tools/bootstrap/Scripts/uv lock --check --offline
git diff --check
```

Use a fresh work directory and the Windows account with Docker Desktop access. The report-only command checks all rewards, artifact inventories, answer digests, diagnostics and result identities, then prints compact JSON. The new runner and audit are outside the task package. Existing industrial code, verifier, evidence, manifest and images required no correction.

## Release handoff

After the native runs, **246 development tests passed in 83.35 seconds**, matching the Phase 5 count. Ruff lint and formatting, offline lock consistency, fixture drift and fixture validation passed. Both reviewed digest sets matched. The public Draft 2020-12 schema and a collected native answer validated. Standalone Harbor all-rule lint returned zero findings. Git whitespace validation passed. Packaging inputs were unchanged, so the Phase 5 Docker smoke suite was not repeated.

Validate an exact future release commit from a fresh checkout with the required executable modes and reviewed digests. Follow the maintainer approval and upstream validation workflow. The observed trials establish local native execution on the candidate. They supply no frontier-model success-rate estimate. Phase 7 scope, choice of model, budget and authorization remain separate decisions.
