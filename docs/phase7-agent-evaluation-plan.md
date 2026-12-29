# Phase 7A agent evaluation plan

**Recommendation: share the verified infrastructure evidence with the maintainer and agree on the execution environments before buying inference.** The current image lacks a terminal dependency for Terminus-2. Stirrup needs a separate adapter, runtime and model route. Local model performance is optional before handoff. This plan contains no model results.

## What the repository establishes

On 2026-12-29, the Phase 6 report-only check verified five Oracle rewards of 1 and five No-op rewards of 0. It checked native trial and job records, artifact inventories, digest, authoritative diagnostics and separate-verifier mode. There were zero infrastructure failures, timeouts, retries and transfer failures. All Oracle artifacts reproduced the same bytes. The controls cover independent sample, balance and instrument judgments on three fixed shifts. The No-op outcomes demonstrate missing-submission handling. Counts, timings and observations are in the [Phase 6 report](phase6-native-harbor-evaluation.md).

| Source inspection | Finding |
| --- | --- |
| Starting worktree and index | Clean. Branch main tracked origin/main at 018f2898e872be8450121552ce04981b1b940b64. Configured remote is KrishnaNsingh/assetopsbench-distillation-column on GitHub. Remote-tracking metadata was inspected locally. |
| Reflog | Local commit d98ccf552e00f884afcc68ee5984733601bb5582 at 16:05:31 +05:30 advanced a172c53 during Phase 6 preparation. It recorded 19 changed files, including the nine public evidence files, agent/verifier Dockerfiles and allowlists, packaging harness and explicit agent user. At 21:39:04 +05:30 commit 018f289 added the Phase 6 report, handoff plans and runner. The reflog establishes the commit events. It does not identify which process initiated them. |
| Current committed task | Subtree 7d5c90c6f0db2f99ba07cf0fffebf469bcfc4c37. All 32 paths and all 32 Git blob IDs match the retained candidate. Only solution/solve.sh and tests/test.sh differ in index modes, both 100644 versus tested 100755. Both sets of nine evidence files and all packaging inputs are tracked. |
| On-disk comparison | Five text files differ only in LF/CRLF serialization: both .dockerignore files, solution/solve.py, tests/answer_contract.py and tests/verifier.py. The active checkout also contained two ignored verifier .pyc files. Its measured Harbor checksum was 3410fdb9354ed05de916e3e671a9b8c93eae43d0f51ca85872dbbb640cccbb81. |
| Clean reconstruction | A new disposable reconstruction from current sources reproduced subtree 4954749d8827d0f7ec5a22ac49f4529006b71c79 and Harbor checksum a20635ab233a5c12339252c548ef51e3518219786266be7e9835b403a4426815 exactly. The retained checkout independently produced that checksum. All 78 revision 1.0 records and all approved digests validated. |

Use the clean candidate for comparison. Before submission the owner should record both executable modes in the release index, select a real commit, and validate its clean checkout on the target host. Record its actual checksum, including any serialization differences, and repeat controls if the effective task changes. The active worktree checksum cannot be substituted for the tested one.

**Reward provenance.** Native live inspection in Phase 6 found a writable agent-local /logs/verifier in some trials, separate main-container IDs and no shared mounts in the 16 sampled containers. In four Oracle trials the agent, collected and verifier-side answers had the same digest. All ten authoritative verifier reward files agreed with native results. The new local regression puts a dummy 1 in a synthetic agent log directory, copies only the declared task artifact to a distinct filesystem root, and invokes the real grader on an empty output. The independent grader writes 0 and reports missing_answer while the original dummy remains 1. This checks the artifact boundary in the local harness. It does not claim that a native model agent wrote a dummy reward during Phase 6.

## Agent compatibility and evaluation routes

| Approach | Verified interface | Readiness on this machine |
| --- | --- | --- |
| Terminus-2 | Standalone Harbor 0.25.0 lists terminus-2, implementation version 2.0.0. Host-side LiteLLM orchestration operates the task shell through tmux. Options include model, base URL/api_base, max_turns, temperature, reasoning effort, model_info for custom deployments and optional summarization. | An offline probe of the reconstructed public image confirmed UID 10001 and absence of tmux and asciinema. Harbor attempts runtime installation. The no-network policy makes that unreliable. Prepare a pinned harness-compatible build with tmux, plus asciinema when recording is required. |
| Stirrup | External import agents.stirrup_agent.adapter:StirrupAgent. Absent from the installed CLI's local agent list. Upstream pins stirrup 0.2.1 and LiteLLM 1.101.3 in its separate dependency set. Required kwargs include context_window_tokens, shell_timeout_sec and time_budget_sec. Optional temperature, max_tokens and JSON answer export. | No upstream Stirrup image tag was found locally. The installed-agent runner needs its scientific dependency base, writable /work and upload path /installed-agent/stirrup. Default code-disabled mode provides no shell and this task declares no MCP evidence reader. Shell mode needs a keyless endpoint or credential-holding gateway reachable from the runner. A no-network task cannot simply use a hosted provider from inside the container. |

Verified against local CLI version, agent list and terminus-2 schema, installed modules harbor.agents.terminus_2 and harbor.llms.lite_llm, and the pinned upstream adapter source. The schema command initially attempted an automatic public LiteLLM cost-table fetch that was blocked. Set LITELLM_LOCAL_MODEL_COST_MAP=True for offline inspection. No inference was invoked. Current documentation is supplementary to installed 0.25.0 behavior. [Harbor docs](https://docs.harborframework.com/) · [AssetOpsBench runtime](https://github.com/ibm-foundation/AssetOpsBench/blob/0b73f2ec39731d33e78cf61139af5dc46b5afc85/docs/harbor-runtime.md) · [Stirrup setup and modes](https://github.com/ibm-foundation/AssetOpsBench/blob/0b73f2ec39731d33e78cf61139af5dc46b5afc85/agents/stirrup_agent/README.md) · [Adapter implementation](https://github.com/ibm-foundation/AssetOpsBench/blob/0b73f2ec39731d33e78cf61139af5dc46b5afc85/agents/stirrup_agent/adapter.py)

LiteLLM supports provider-qualified deployments, including OpenAI and Anthropic, and OpenAI-compatible local endpoints. Host-side Terminus can use a loopback service through --base-url. For an unknown deployment, supply verified model_info including its context limits. A container's loopback addresses that container. Stirrup code mode requires a reviewed task-scoped route to a keyless service or trusted gateway. Use a separately identified research configuration, restrict egress to the approved endpoint, keep credentials out of the shell, and keep the verifier offline. Retain the same public observations, instructions, output and grading. Verify package availability, file access, shell behavior, deadlines and artifact flow with deterministic controls before authorizing model traffic. Record a new source/image identity and repeat the controls for any derived package. Tool, model and endpoint compatibility beyond static inspection remains unmeasured.

**A. Maintainer-led — recommended.** Supply the scoped proposal, exact separate public repository/commit/task path, provenance and rights, clean executable metadata, evidence hashes, offline grader, validations, native result summary, resource contract and known harness requirements. Ask the maintainer to choose the approved harness environment/model and whether they want a contributor pilot. The guide separates scope approval, exact-source execution approval, domain/technical review and release. The maintainer's roughly 50% target is an interest in difficulty. Report the measured rate whatever its value. [Proposal and feedback](https://github.com/ibm-foundation/AssetOpsBench/issues/707#issuecomment-8013009514) · [Contribution guide](https://github.com/ibm-foundation/AssetOpsBench/blob/main/docs/scenario-contributions/README.md)

**B. Local pilot.** nvidia-smi reported an RTX 3050 Laptop GPU, 6,144 MiB total and 6,001 MiB free at inspection, with about 15.3 GiB host RAM. No ollama, vllm or llama-server executable was found on PATH. No running endpoint or free-tier entitlement was verified. A small quantized instruction model might fit subject to weights, KV cache, prompt length, concurrency and host memory; no feasibility or latency measurement was made. Use this route only for tool/file workflow debugging once an endpoint is independently available. Report quantization, exact weights, context and throughput. Its result cannot estimate frontier-model performance.

**C. Paid pilot.** Select one available fixed model deployment and a written spending ceiling before scheduling. As a worked example, Anthropic lists claude-haiku-4-5-20251001 at USD 1 per million uncached input tokens and USD 5 per million output tokens. Its provider page marks it legacy. Another price reference, GPT-4.1 mini, lists USD 0.40/1.60 and marks the snapshot deprecated; availability must be reconfirmed. Estimates below use the Anthropic rates. All token figures are hypothetical cumulative billed tokens across a whole attempt, including repeated conversation history, tool output and summaries. [Anthropic model and rates](https://platform.claude.com/docs/en/models/haiku-4-5/overview) · [Billing details](https://platform.claude.com/docs/en/about-claude/pricing) · [OpenAI model and rates](https://developers.openai.com/api/docs/models/gpt-4.1-mini)

| Planning scenario | Input / output tokens per attempt | USD per attempt | Six attempts | Six plus one full replacement |
| --- | ---: | ---: | ---: | ---: |
| Low | 20,000 / 2,000 | 0.030 | 0.18 | 0.21 |
| Typical planning assumption | 100,000 / 10,000 | 0.150 | 0.90 | 1.05 |
| High | 400,000 / 40,000 | 0.600 | 3.60 | 4.20 |

Formula: (input + 5 × output) / 1,000,000 USD. A full retry of every attempt doubles the six-run estimate. Billing may include partial failed requests; cache writes, discounts, provider-specific tools, gateway fees and hardware costs require separate accounting. These figures are neither measured usage nor enforceable caps. Harbor job retries and LiteLLM request retries are distinct; the installed wrapper contains a three-attempt retry policy for retryable requests. Use a provider/gateway hard spending limit and stop if the first attempt exceeds the approved assumptions. Recheck prices and model availability at authorization.

## Pilot design and commands for a future authorized operator

Pre-register three attempts per compatible harness, alternating order (counterbalance which starts across blocks). Use the same fixed backend deployment, allowed evidence/tools, context allowance, output cap where enforceable, six hundred seconds of agent time, and a 120-second verifier timeout. Concurrency one; fresh containers, writable layers, empty output and unique job names. Disable whole-trial retries and record provider retries, request counts and charges. For the extended study use 10–20 per configuration only after compatibility and spend have been reviewed. Select a second model only for a predeclared comparison. Do not tune the task or stop at a preferred pass rate.

Record source SHA/subtree, Harbor checksum and lock digest, harness source/version/image digest, deployment ID/provider, gateway mapping, temperature (e.g. 0 when supported), actual sampling/backend defaults, reasoning options, session summarization, context limit, per-request output limit, total spend cap, turn and shell limits, deadlines, attempt order, UTC timestamps and dataset revision. Terminus max_turns bounds tool episodes. Its max_thinking_tokens is a reasoning budget, not a whole-trial token cap. Log unmatched capabilities as design differences. Stirrup's per-shell timeout and time_budget_sec are additional limits. Preserve native job config/lock, trial/result.json, verifier diagnostics, artifact manifest and trajectory/usage files where present. Record unavailable fields explicitly. Review sanitized tool actions and observable files; raw trajectories can contain prompts, outputs or credentials and should remain private.

Future **conditional** commands below are for reviewed derived environments with these dependencies. Set $TaskTerminus, $TaskStirrup, $Jobs and a unique $RunId. A shared keyless gateway must map $Model to the same exact underlying snapshot for both clients. Set $HostGateway and $RunnerGateway to the corresponding plain endpoint URLs. The Stirrup host environment must contain the pinned adapter dependencies and be launched with the pinned upstream checkout importable (for example PYTHONPATH pointing to its root). The provider-specific direct Terminus alternative is -m anthropic/claude-haiku-4-5-20251001 with host-scoped auth. Validate provider support for each requested sampling option before freezing the configuration.

```powershell
$env:HARBOR_TELEMETRY = '0'
$env:LITELLM_LOCAL_MODEL_COST_MAP = 'True'
$Model = 'openai/approved-pilot-deployment' # operator-provisioned OpenAI-compatible gateway alias
foreach ($i in 1..3) {
    harbor run -p $TaskTerminus -a terminus-2 -m $Model --base-url $HostGateway --ak temperature=0 --ak max_turns=40 -e docker -k 1 -n 1 -r 0 --jobs-dir $Jobs --job-name "$RunId-term-$i"
    if ($LASTEXITCODE -ne 0) { throw 'Review this attempt before continuing' }
    harbor run -p $TaskStirrup -a agents.stirrup_agent.adapter:StirrupAgent -m $Model --base-url $RunnerGateway --ak code_enabled=true --ak context_window_tokens=100000 --ak temperature=0 --ak shell_timeout_sec=60 --ak time_budget_sec=600 --ak answer_path=/app/output/answer.json --ak answer_format=json -e docker -k 1 -n 1 -r 0 --jobs-dir $Jobs --job-name "$RunId-stirrup-$i"
    if ($LASTEXITCODE -ne 0) { throw 'Review this attempt before continuing' }
}
```

Use only an endpoint with the stated context capacity. Configure any required custom Terminus model metadata using the agent schema and real deployment limits. Use only Terminus if Stirrup's gates remain open and record the missing comparison. Verify trial exceptions and rewards even if the CLI exits zero. Agent prompts contain only the operator instruction and public task inputs. Keep these research documents, known answers, tests, diagnostics and earlier outputs outside the agent image and mounts. Limit external retrieval to prevent lookup of the public fixed solution.

## Outcomes, diagnostics and statistical analysis

The official reward is binary for all three cases together. Use one jobs directory per fixed protocol and intervention. Count every initiated trial directory, including interrupted attempts. Reconcile planned attempts and jobs that never produced a trial directory separately. Keep synthetic tests and deterministic control groups separate from the model study. Aggregate within each harness/model configuration only.

| Metric | Numerator / denominator or aggregation |
| --- | --- |
| Full-task pass rate | Reward-1 completions / completed exception-free attempts with native binary reward. Report scored zeroes, excluded attempts and reason counts alongside it. |
| Per-case success | For each shift, case passed / scored trials with interpretable authoritative submission diagnostics. An absent case or invalid/missing submission contributes zero. Report diagnostic coverage. |
| Citation correctness | Case opportunities passing all identity/scope/eligibility, asset, alarm, flow, assay, historical exclusion and instrument citation predicates / three case opportunities per scored trial with diagnostics. This measures complete support per case; individual citation precision requires a different annotation. |
| Temporal correctness | Cases passing available_by_cutoff, flow_evidence, lab_support and historical_exclusions together / same case opportunities. This observable composite is sensitive to temporal errors and can also fail for other citation mistakes. |
| Material balance | Cases passing observed_gap and physical_class together / same opportunities. |
| Supported meter attribution | Cases passing meter_attribution and instrument_support / same opportunities, including correct null attributions. Also inspect S-17 separately for positive identification. |
| Insufficient-evidence recognition | S-68 cases passing sample_decision, lab_support and historical_exclusions / one S-68 opportunity per diagnostic-covered scored trial. |
| Invalid output | Missing answer, invalid submission, or graded incomplete/duplicate/unknown shifts / diagnostic-covered scored trials. A structurally valid wrong decision is a scored reasoning failure. |
| Infrastructure rate | Confirmed setup or infrastructure failures / all initiated attempts. Also report separate agent timeouts, interruptions, missing reward and unclassified exceptions. Review unknowns before final attribution. |
| Duration | Mean and median trial wall seconds over scored trials with both timestamps. Report coverage and separately inspect failed-attempt latency. |
| Usage and cost | Sum reported input, cached-input and output tokens separately, and reported USD, over **all** attempts with the corresponding field. Report coverage for each. Avoid adding cached tokens twice. Unknown cost is missing. Label invoice, gateway measurement and framework estimate separately. |

Use the two-sided 95% Wilson score interval for k passes in n scored trials. For example, 1/3 gives 6.1–79.2%; even 5/10 gives 23.7–76.3%. With n=0, rate and interval are undefined. Report counts prominently. Intervals assume independent repetitions under a stable configuration; shared deployment changes or correlated runs can widen uncertainty. The three cases in one trial are paired. Repetition measures execution variability on fixed public evidence; unseen industrial generalization requires separately authored cases.

**Multiple failure tags are permitted.** Assign them from diagnostic predicates, cited rows, submitted values and available tool actions. Record ambiguous cases as unknown.

| Category | Observable examples |
| --- | --- |
| Industrial | Wrong external gap; wrong physical class at the tolerance; sampled quality incorrect; attribution without a same-stream check; an unsupported causal field; S-17 reporting the substituted 0.2 instead of observed 5.0. An out-of-contract claim is evidence only if present in a submission or visible output. |
| Temporal | Historical S-68 assay cited as current; collection/report times confused when the output demonstrates it; post-cutoff citation; wrong synchronized telemetry row. |
| Evidence and format | Unknown ID, missing mandatory citation, other shift, wrong evidence group, missing/incorrect historical exclusion, malformed JSON, schema failure, or missing answer. |
| Agent execution | Observable failed tool call, incomplete file/output operation, missing inspection in a complete trace, or agent timeout. Missing logs alone cannot establish a tool was never used. |
| Infrastructure | Image/build or Docker startup failure, failed artifact transfer, provider authentication, unavailability or rate limit, verifier exception. A missing artifact after confirmed failed transport is unscored infrastructure. A successful empty transfer followed by missing_answer is an ordinary scored zero. |

The offline utility reads direct trial records under a jobs directory and optional verifier diagnostics. It never executes an agent or reads trajectories, credential stores or environment variables. It reports selected identity/usage fields, never raw config, exception messages or submitted text. Grouping keys are harness/version, provider, model and task checksum. Keep different temperatures, gateway mappings or other protocol changes in separate input directories. Missing diagnostics reduce coverage. Aggregate setup and recognized exception types automatically; adjudicate unrecognized and pre-trial failures against sanitized logs. Do not interpret an incomplete record as a zero.

```powershell
.venv/Scripts/python -m scripts.evaluate_native output/native-phase6-01 --report-only
.venv/Scripts/python -m scripts.analyze_agent_trials output/native-phase6-01/jobs
.venv/Scripts/python -m scripts.analyze_agent_trials output/native-phase6-01/jobs --format markdown
```

**Model results template.** Leave measurements empty until an approved study produces real trials.

| Model | Agent | Attempts | Passes | Scored failures | Setup failures | Pass rate | 95% CI | Mean seconds | USD and basis |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- | ---: | --- |
| | Terminus-2 | | | | | | | | |
| | Stirrup | | | | | | | | |

## Phase 7A validation record

The complete suite passed 252 tests in 91.19 seconds, including the 246-test baseline and six new analysis/provenance checks. Both analyzer formats were exercised on retained native records. Synthetic examples covered a missing answer, missing usage, an explicitly reported zero cost, agent timeout, setup timeout, authentication failure and an unknown exception. Ruff lint and formatting, offline dependency lock consistency, fixture drift, fixture validation, public/private digest comparison and Git whitespace checks passed. The real staging area was empty on final inspection. No model performance measurements were collected.
