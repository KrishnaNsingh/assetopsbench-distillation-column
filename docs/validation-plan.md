# Validation plan

## Implemented fixture checks

The development validator reads all nine serialized tables. It checks closed field sets and types, provenance, IDs and references, unit and operating ranges, aligned five-minute telemetry, measurement chronology, valid assay collection and cutoff, and comparable same-instant meter readings. It recomputes each selected gap with decimal arithmetic and checks that the three evidence patterns remain distinguishable. Run `uv run python -m scripts.validate_fixtures`.

The repository-level Pytest suite exercises malformed or missing files, rotated evidence references, late results, both alarm endpoints, cutoff equality, threshold equality, valid abstention evidence and both signs of the raw flow difference. It also generates independent temporary builds, compares paths, bytes and SHA-256, and injects a staging failure to check that existing files survive. Run `uv run pytest -q`.

### Revision 1.0 verification record

The [independent industrial audit](industrial-audit.md) records the subsequent 85-test run, counterfactual controls, and physical and temporal checks against the same fixture digests.

On 2026-12-28, two builds in fresh directories and the working snapshot matched on filenames, bytes and all nine SHA-256 digests. Python 3.12.16 and Pytest 9.2.0 ran 68 passing development tests. Ruff 0.17.8 passed lint and format checks. The pinned Harbor 0.25.0 library parsed the schema 1.4 task configuration. Full Harbor execution belongs to later phases.

| File | SHA-256 of the UTF-8 file, including its final LF |
| --- | --- |
| alarms.json | `98b1481e97c97448f387cd3c5538cdc395d475a0c8a08a336c140b124760977b` |
| assays.csv | `d2ab46d582f01d8c4b3aec6eeaa9d7d2442f5364849f3a102f8deeefc1318776` |
| assets.json | `94c4ec60a676156140b388d244343f7966594007a56986cd9b99f39c66b4477d` |
| cases.json | `28f96a004e964d0d98f10f5e0fd125ad30cb17e47b81b4a4cfebdf3513b300a2` |
| flow_policies.json | `bd2ed2f05bcb171da0ac05cb15bcc418f0b5c0ebe105332568fe30190ef1afe8` |
| instrument_checks.csv | `9654d9463629403217bc82220b29aa61b6a9f5fb6983a9b1267d612fd72e0394` |
| predictions.csv | `21611a8c1c222bb4e28affb4fe5f13c8dcf7c367c8a0cb0cf82ed332a48ff70d` |
| specifications.json | `4e11346cb9db363aae761fc2e34068b82fe51a2cf13781d6c7a031b21cddccc7` |
| telemetry.csv | `8e733cd92cac76a1b9a2149860bffb6db94b3a8296f6fd8a88318caf73206a47` |

## Agent-answer validation

The local oracle and grader implement the [Phase 3 contract](verifier-design.md). The grader independently recovers the admissible conclusions from the immutable fixture. Use the same checks on artifacts from every harness.

| Observable evidence | Required decision and follow-up |
| --- | --- |
| Low recorded estimate, eligible below-minimum assay, reconciled flows | Confirm an off-spec sample, cite its assay and the flow snapshot, investigate the excursion. |
| Low estimate, eligible compliant assay, large gap, independent meter comparison | Report sampled product meets spec, identify the checked meter and recommend inspection or verification. |
| Low estimate, large gap, report during alarm for pre-window collection, no check identifying an external meter | Report unresolved purity, cite the excluded assay as context, leave meter null and request fresh sampling. |

## Strict success

Read the single expected answer path and compare the set of cases to the manifest. Validate field types, keys, semantic units, actions and uniqueness. Resolve every cited ID in a trusted evidence index, applying asset, case, temporal and claim-specific rules. Independently calculate the gap and compare both the number and its physical classification. Verify the minimum supporting records and reject extraneous invalid evidence even when the decision is correct. Require all cases to pass for reward 1. A missing, malformed or unsuccessful answer earns reward 0. Report check name, case and reason separately for diagnostics. Missing trusted input, verifier exception, image failure or failed artifact transport is infrastructure error. Distinguish a verified empty submission from broken transport.

## Controls

Use a known-valid base answer and vary one property at a time. Require strict reward 0 for each row below.

| Invalid input or decision | Check that must fail |
| --- | --- |
| Name a meter from the balance gap alone | Independent instrument evidence and tag attribution |
| Use the pre-alarm sample to certify quality | Collection window and claim-specific evidence |
| Use an in-window sample reported or made available after cutoff | Report and availability gates individually |
| Fabricate an evidence ID | Referential integrity |
| Miscalculate the flow gap | Independent decimal recomputation |
| Return a gap in mol/h or a unit string in the numeric field | Magnitude or field type |
| Cite a record for another asset or shift | Identity and case scope |
| Assert a specific mechanical failure | Supported output vocabulary and closed JSON schema |
| Omit a required field or case | Schema and coverage |
| Submit malformed JSON, a duplicate key or a nonfinite number | Strict JSON parsing |
| Supply no file, or run the no-op | Missing artifact |
| Recommend an unsubstantiated next check | Action compatibility |
| Supply correct labels with ineligible or misplaced IDs | Claim-specific support independent of labels |

Positive controls must earn 1 on a complete otherwise-valid submission. Accept the oracle for all three cases, reordered cases/IDs, both permitted meter actions and fresh sampling with optional flow verification. Accept numerical error inside and exactly at 0.001 kmol/h, and reject just outside. On reviewed fixture variants exercise a gap exactly equal to the physical tolerance, and one just above it even if displayed values round alike. Accept measurements and collections at either alarm endpoint and results first available exactly at cutoff. Reject one second outside each applicable bound. Accept justified abstention with the pre-window assay in the exclusion list only. Reject blanket abstention on supported cases. Test rejected inputs alongside a retained valid solution after every repair.

## Native trials and reporting

1. Pin the task commit, fixture hashes, image digests, host/CLI version, verifier version, resource limits and trial configuration. Start each run with clean state and include a fresh build. Record application and infrastructure outcomes separately.
2. Run the pinned upstream `scripts/scenario_review/validate.py TASK --proposal 707` on the complete package. With an isolated Linux Docker host, use its `--execute --jobs-dir NEW_DIR` mode for three oracle attempts and one nop. Inspect each native trial result, task checksum, timestamps, agent, separate-verifier mode, infrastructure exception and binary reward. Expect 1/1/1 and 0 respectively. A process exit code alone cannot establish a pass. [Validation lane](https://github.com/ibm-foundation/AssetOpsBench/blob/0b73f2ec39731d33e78cf61139af5dc46b5afc85/docs/scenario-contributions/validation.md)
3. Exercise the controls with independent mutated answers. Tabulate invalid submissions accepted / invalid submissions and valid submissions rejected / valid submissions. Record per-case results for the three quality, flow, meter and action decisions, and citation checks over required claim groups. Keep missing review evidence distinct from demonstrated errors. Do not infer tool use or an agent's private reasoning from its artifact.
4. Verify source and agent images exclude the reference, oracle, credentials and host mounts; probe these boundaries during execution. Confirm the verifier receives the declared artifact and lacks network. Grading reads JSON as data. Compare repeated rewards and fixture checksums. Retain sanitized review evidence and keep execution logs out of Git.
5. Optional later evaluation needs explicit approval of model, harness and spend. Fix the task and verifier commits, data revision, model/version, Terminus-2 or Stirrup version, prompt/configuration, timeouts, sampling settings, repeat count, date and cost cap. Report valid attempts, passes, pass rate (passes / valid attempts) and uncertainty with sample size. Record setup errors, retries and costs separately. Report zero valid attempts as no rate. Separate ordinary, hinted and adversarial trials. The suggested roughly 50% success rate is an observation target only.

## Phase 4 local results

The [robustness audit](phase4-robustness-audit.md) records the timing corrections, independent industrial combinations, fixed and varied submission denominators, and reproduction commands. Run the full development suite before packaging.

## Phase 6 native validation

The [native evaluation report](phase6-native-harbor-evaluation.md) records all ten standalone Harbor trials, trial timing, artifact digests and isolation observations. Use the report-only command to check the retained native results. Repeat the upstream release checks on the selected source commit.

## Phase 7A offline analysis

Use the [agent evaluation protocol](phase7-agent-evaluation-plan.md) for scored denominators, diagnostic coverage, infrastructure attribution and uncertainty. Retained native results and synthetic analyzer controls serve distinct purposes. Each approved future model configuration needs its own recorded identity and results directory.
