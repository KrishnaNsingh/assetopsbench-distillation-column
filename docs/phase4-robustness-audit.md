# Phase 4 robustness audit

**Conditional GO for local packaging.** On the reviewed evidence, the grader distinguishes supported decisions from plausible labels with the wrong evidence. Two medium-severity timing defects affected inconsistent development snapshots. The corrections enforce the existing chronology. A clean checkout still needs the nine public evidence files. Fixed-snapshot success measures conformance to this exercise and provides little evidence of generalization.

## Scope and provenance

Reviewed local project and task instructions, plans, engineering audit, fixture schema, generation and validation code, released schema, task manifest, both executable implementations and development tests. Starting source was `8558beb7af6d9144767a8fcf76d048973bf1a737`. The upstream issue and first requested feedback were visible. The second comment anchor returned an issue rendering ending after the December 15 comment, and the comment API was unavailable via the research tool. For that update the audit used the prior local review in the implementation plan. The original project supplies industrial context. The contribution guide distinguishes local preparation, scope approval, execution authorization and release. [Issue and first feedback](https://github.com/ibm-foundation/AssetOpsBench/issues/707#issuecomment-7724233765) · [Second feedback](https://github.com/ibm-foundation/AssetOpsBench/issues/707#issuecomment-8013009514) · [Contribution guide](https://github.com/ibm-foundation/AssetOpsBench/blob/main/docs/scenario-contributions/README.md) · [Engineering project](https://github.com/KrishnaNsingh/Distillation-Column-Prediction)

## Dataset and baseline

The pre-edit suite passed all 144 tests. This reproduced the five valid fixed submissions, 45 invalid controls, three equivalent oracle outputs and missing-answer behavior. The final oracle ran three more times in fresh directories. Each scored 1 and produced SHA-256 `536c2e93a3803b89a3e13c107cf896136803549538d53d387ad0ab230efd6c0e`. A missing answer subsequently scored 0 using a previously successful log directory.

The pre-edit SHA-256 inventory for all nine public files and their nine trusted counterparts matched the [per-file Phase 2.5 digest record](validation-plan.md#revision-10-verification-record). The final release-file check repeated all comparisons. The private manifest SHA-256 was `62e12d427f4b23cfc2283b47230bad1d2927981f247481dfe7c7299e8e150a16`. All nine public files were untracked, all nine private copies and the digest manifest tracked, and zero evidence files ignored. Counts were 1 registry, 1 specification, 1 policy, 3 cases, 3 alarms, 48 telemetry rows, 12 predictions, 6 assays and 3 comparisons. Generation drift and serialized fixture validation both passed for revision 1.0.

## Engineering decisions

| Shift | Sample decision | Signed F-D-B / absolute gap, kmol/h | Meter and next check |
| --- | --- | --- | --- |
| S-42 | 0.820 below 0.85 | +1 / 1 | Unidentified. Investigate process. |
| S-17 | 0.890 meets 0.85 | +5 / 5 | FT-103. Verify or inspect this meter. |
| S-68 | Unresolved | +5 / 5 | Unidentified. Obtain a fresh sample. |

For S-17 the transfer comparison differs by 5.2 kmol/h, beyond the independent 0.5 allowance. Substituting 65.2 for the observed bottoms flow of 60 gives a signed residual of -0.2 and an absolute diagnostic gap of 0.2. The required observed gap is 5. Physical acceptance includes 2.0. Numeric answer acceptance includes absolute error 0.001 against the observed gap. At the product minimum of 0.85 the sampled product meets specification.

These balances assume steady molar throughput, negligible accumulation, one feed and two external products. Reflux and overhead vapor are internal streams. FT-105 measures vapor entering the total condenser. Its local check is vapor minus reflux minus distillate. The synthetic channels support neither a reboiler vapor measurement nor thermodynamic performance validation. The assay establishes the sampled product condition only. A reconciled balance can coexist with an independently discrepant meter, and an imbalance by itself cannot locate one.

## Counterfactual matrix

The paired tests write temporary public and private copies, reverse row order, edit named evidence and pin only the temporary verifier copy. The ordinary CLIs then process those files. Expectations start with the independently authored submission and specify changes from the input design. Each admissible paired test checks oracle fields and all citation groups, grades the full manual answer and grades it again after reversing one quality claim. The other two shifts remain in each submission.

| Sample result | Within, no meter | Within, meter | Outside, no meter | Outside, meter |
| --- | ---: | ---: | ---: | ---: |
| Below, 0.849999 | 3 | 3 | 2 | 2 |
| Meets, exactly 0.850 | 3 | 3 | 2 | 2 |
| Unresolved, invalid assay | 3 | 3 | 2 | 2 |

All 30 passed. The five signed residuals were 0, +1.999999, +2, +2.000001 and -2.000001 kmol/h. The two comparison discrepancies were 0.5 and 0.500001. Additional controls cover above-minimum samples, smaller discrepancies, unrelated internal tags, a different external tag with an inconsistent observed reading, different asset, wrong unit, unsuitable linked telemetry, invalid status and late access. The schema identifies the stream by registered tag plus the linked contemporaneous reading. It has no independent free-text stream field on a check.

Below-spec cases call for process investigation in all four columns. Unresolved cases permit either fresh-sample action. Compliant cases select monitoring, a named-meter check or general flow verification according to the meter and flow evidence. Conflicting eligible assays, a nonunique latest reading and multiple independently discrepant external meters lack a single published resolution. Conflicting assays are an unscored configuration control. The audit assigns no new operator action to these cases.

## Temporal eligibility and attribution

Production-path controls bracket collection and measurement at alarm start/end by one second and bracket report/access at cutoff. They also bracket the trigger event at alarm start, trigger access at its event and log time, and completed-log availability at end/cutoff. Later unavailable telemetry falls back to the eligible 10:25 row, invalidating the check linked to 10:30. An earlier eligible synchronized check can still support a meter independently of which row supplies the reported gap. A check with a mismatched tag, unit, time or asset cannot support the attribution. Only the linked low prediction explains the trigger.

A collected-before-window sample reported at either endpoint belongs in historical exclusions if available by cutoff. Reports before start or after end fall outside that group. Reporting and access can follow the alarm while an in-window collection still qualifies. Contradictory laboratory times are ineligible in decision reconstruction and rejected during release fixture validation. Future records are visible to these development programs so that eligibility can be tested. The reviewed snapshot contains no future record relative to its own cutoff.

Both programs independently reconstruct decisions. The oracle uses fixed-width UTC text and public inputs. The verifier parses UTC instants and reads the bytes it hashes in its own trusted directory. Neither imports the other or reads candidate-supplied truth. Shared assumptions about the alarm chronology permitted correlated mistakes, despite separate code. Public instructions specify operator actions, eligible citations and numerical tolerance. The stricter release chronology concerns fixture validity and imposes no additional candidate field.

## Defects and regression history

| Severity | Location | Minimal change to S-17 temporary evidence | Before | After |
| --- | --- | --- | --- | --- |
| Medium | solve.py investigate and verifier.py derive | Move trigger measurement to start +1 s, move trigger availability to start -1 s, place it 1 s after the completed log, or issue the log 1 s before end. Test each separately. | Oracle produced an answer on all four. Verifier scored an absent submission on the last two. Six failures in eight checks. | Both reject all four configurations. Grader exits nonzero with trusted_reference_error and no reward. |
| Medium | Same functions, case selection | Set S-17 case register availability to cutoff +1 s. | Both programs used an unavailable manifest. Two regression checks failed. | Oracle stops before writing a fresh answer. Grader reports an unscored trusted configuration error. |

The input validator already encoded these chronology constraints. Both fixes are limited to decision reconstruction. The original eight checks passed immediately after the first correction. All ten targeted checks passed after the second. None of these defects changed a reviewed decision. Existing controls also confirmed that missing/corrupt trusted inputs clear stale text and JSON rewards. Candidate errors receive ordinary diagnostics and reward 0. Injected execution failures remain unscored.

## False acceptance and rejection

| Population | False accepts / invalid | False rejects / valid |
| --- | ---: | ---: |
| Phase 3 controls on the fixed snapshot | 0/45 | 0/5 |
| Additional fixed submissions | 0/3 | n/a |
| New paired development submissions | 0/82 | 0/82 |
| Additional concordant-assay citation choices | n/a | 0/3 |
| Full fixed-answer replay on changed evidence | 0/30 | n/a |

Counts are submission executions within the named controls. Development conditions overlap by design. Confidence intervals or population error rates would be misleading. The 82 paired decisions cover 30 factorial combinations and 52 admissible time/scope controls. The extra three valid answers cite either qualifying assay or both. The five original valid submissions are variants of one hand-authored answer.

Fixed controls cover incorrect assay, telemetry, meter, asset, action, exclusion reason and evidence group, unknown IDs, missing mandatory links, duplicates, unrelated extras, substituted gaps, erroneous sign/class and physical-vs-numerical boundaries. Correct actions with unsupported claims still fail. Reordering, alternate actions and equivalent numbers pass. Additional fixed controls cover null quality, an array in place of the evidence object and a number immediately outside the lower numeric boundary.

All three final oracle documents passed the public Draft 2020-12 schema. Nine independently checked numeric-field representations agreed between the schema validator and private shape checker. Byte size, UTF-8, duplicate JSON keys and nonfinite tokens are parser-level checks. Cross-case completeness, exact evidence roles, cutoff eligibility and numerical agreement require semantic grading.

## Shortcut measurements

Decision accuracy counts the named marginal claim. A supported hit requires the shortcut to supply applicable evidence for that decision. The latest-report baseline selects an actual assay and uses its value with the specification. The other marginal rules supply no qualifying claim support. The meter rule scores exact meter ID or null. The fresh-sample rule predicts unresolved quality. Classification-only rules receive no full-task reward measurement.

| Shortcut | Decision, fixed /3 | Decision, varied /30 | Supported, fixed / varied |
| --- | ---: | ---: | ---: |
| Always below specification | 1 | 10 | 0 / 0 |
| Trust the trigger prediction | 1 | 10 | 0 / 0 |
| Always request a fresh sample | 1 | 10 | 0 / 0 |
| Most recently reported assay | 2 | 20 | 2 / 20 |
| Memorize quality by shift ID | 3 | 10 | 0 / 0 |
| Quality from gap and check tag | 3 | 10 | 0 / 0 |
| Name FT-103 whenever unbalanced | 2 | 15 | 0 / 0 |

Full replay of the independent valid submission earned reward 1 on the original task and reward 0 on all 30 changed tasks. Only the varied S-17 decision enters the marginal denominator each time. The replay reward covers all three shifts. Evidence-backed scoring can reject a stale answer when evidence changes. It cannot distinguish memorization from reasoning on identical inputs.

The cases share filenames, asset ID, equal per-shift row counts, complete fields and low triggers. Those features alone cannot separate the three original quality labels. Shift IDs, dates, stable evidence IDs and stable positions permit lookup. Meter tags and gaps in combination happen to recover every fixed quality decision. The reversed records and earlier relabeling controls test accidental implementation dependencies. The public schema and instructions reveal the output vocabulary, three-case count and action mapping. This is required task information. Future claims about generalization would need a separately authored evaluation set with independently varied conditions and a defined release policy. These development controls are visible and were used during correction.

## Reproduction

Run from the repository root in PowerShell with existing environments. The initial baseline used the same full pytest command before edits. To reproduce the red checks historically, apply the regression tests to the recorded starting source in a separate checkout. The judge changes are local and uncommitted.

```powershell
.venv/Scripts/python -m pytest -q
.venv/Scripts/python -m pytest -q tests/test_counterfactuals.py -k inconsistent_trigger_timeline
.venv/Scripts/python -m pytest -q -s tests/test_shortcut_baselines.py
.venv/Scripts/python -m pytest -q tests/test_reference_solution.py::test_release_files_match_public_and_trusted_contracts tests/test_verifier_controls.py
.venv/Scripts/ruff check .
.venv/Scripts/ruff format --check .
$env:UV_CACHE_DIR=Join-Path $PWD '.tools/uv-cache'
$env:UV_PYTHON_INSTALL_DIR=Join-Path $PWD '.tools/python'
.tools/bootstrap/Scripts/uv lock --check --offline
.venv/Scripts/python -m scripts.generate_fixtures --check
.venv/Scripts/python -m scripts.validate_fixtures
git diff --check
git status --short -uall
$t='tasks/condition-monitoring/ethanol-purity-alarm'
Get-FileHash "$t/environment/data/*","$t/tests/reference/*"
git ls-files -- "$t/environment/data" "$t/tests/reference"
git ls-files --others --ignored --exclude-standard -- "$t/environment/data" "$t/tests/reference"
$work=Join-Path $env:TEMP ([guid]::NewGuid())
foreach ($n in 1..3) {
    $a=Join-Path $work "$n/answer.json"
    .venv/Scripts/python "$t/solution/solve.py" --data "$t/environment/data" --output $a
    .venv/Scripts/python "$t/tests/verifier.py" --answer $a --logs "$work/$n/logs"
    Get-Content "$work/$n/logs/reward.txt"
    (Get-FileHash $a).Hash
    .tools/harbor/Scripts/python -c "import sys,json; from jsonschema import Draft202012Validator as V; s=json.load(open(sys.argv[1])); V.check_schema(s); V(s).validate(json.load(open(sys.argv[2]))); print('schema valid')" "$t/environment/answer.schema.json" $a
}
.venv/Scripts/python "$t/tests/verifier.py" --answer "$work/missing.json" --logs "$work/3/logs"
Get-Content "$work/3/logs/reward.txt"
```

## Phase 5 recommendation

Final validation passed 246 development tests in 80.95 seconds, up from 144 in 6.59 seconds. Ruff lint passed and its formatting check accepted all 25 Python files. The offline lock check resolved eight packages. Fixture generation drift, fixture validation, release digest comparison, Draft 2020-12 validation and Git whitespace checks passed. Git reported working-copy line-ending notices. All development variants stayed outside the task environment.

Created this audit, `tests/test_counterfactuals.py` and `tests/test_shortcut_baselines.py`. Modified `tests/test_verifier_controls.py`, the task's `solution/solve.py` and `tests/verifier.py`, and the validation and implementation plans. The nine untracked public files predate this audit.

Include the reviewed public bytes in the eventual source package and verify them from a clean checkout before selecting a release SHA. Preserve the agent/private boundary and independent digest checks in packaging. Domain review of chosen tolerances, synthetic comparators and advisory actions remains open. This audit supports local packaging preparation. Native execution, trial evidence and release approval remain separate milestones.
