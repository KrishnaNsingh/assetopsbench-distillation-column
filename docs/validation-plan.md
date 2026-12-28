# Validation plan

These are planned checks. The fixtures, oracle and grader have yet to be implemented. Ground truth comes from timestamped records, calibrated comparisons and the published specification. A grader must independently recover each answer from the immutable fixture. Use the same checks on artifacts from every harness.

| Observable evidence | Required decision and follow-up |
| --- | --- |
| Low recorded estimate, eligible below-minimum assay, reconciled flows | Confirm an off-spec sample, cite its assay and the flow snapshot, investigate the excursion. |
| Low estimate, eligible compliant assay, large gap, independent meter comparison | Report sampled product meets spec, identify the checked meter and recommend inspection or verification. |
| Low estimate, large gap, report during alarm for pre-window collection, no independent check | Report unresolved purity, cite the excluded assay as context, leave meter null and request fresh sampling. |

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
