# Evidence contract, draft 1

This specification governs Phase 2. The agent's exact deliverable is in the [task instruction](../tasks/condition-monitoring/ethanol-purity-alarm/instruction.md).

## Inputs

Use a flat `/app/data` directory. JSON files hold arrays of objects. CSV files have a header and one observation per row. In each table require an opaque globally unique `evidence_id`, an `asset_id`, UTC `available_at` and an explicit `synthetic` flag set to true. Require `case_id` on shift-specific records. Use lowercase true/false in CSV. Retain decimal strings as written when parsing CSV. Give files neutral names and never encode a conclusion in an identifier. A case references shared asset and policy records by ID.

| File | Additional required fields and interpretation |
| --- | --- |
| assets.json | Asset class, distillate sampling point and tag dictionary mapping the seven operating channels to identifiers and units. Distinguish absolute column pressure from gauge pressure. |
| cases.json | case_id, alarm_id, asset_record_id, specification_id, flow_policy_id, decision_cutoff. One row per independent shift. |
| alarms.json | case_id, start_at, end_at, prediction_id, alarm type. Record available by cutoff. |
| specifications.json | effective_from, minimum_ethanol_mole_fraction, stream (distillate). One applicable issued specification per shift. |
| flow_policies.json | effective_from, tolerance_kmol_h, snapshot selection rule. One applicable policy per shift. |
| telemetry.csv | case_id, measured_at, valid, pressure_bar_abs, top_temperature_c, reflux_kmol_h, vapor_kmol_h, distillate_kmol_h, bottoms_kmol_h, feed_kmol_h. One synchronized snapshot per timestamp and case. |
| predictions.csv | case_id, measured_at, predicted_ethanol_mole_fraction, source_model_id. Predetermined synthetic estimate for the alarm. |
| assays.csv | case_id, stream, sampling_point_id, collected_at, reported_at, valid, ethanol_mole_fraction. Independent laboratory observation. |
| instrument_checks.csv | case_id, meter_id, measured_at, valid, method, observed_rate_kmol_h, reference_rate_kmol_h, allowable_difference_kmol_h, finding. An independent comparison at the same operating point supports a bias when the absolute difference exceeds the stated check limit and the finding agrees. |

Asset, policy and specification records must be issued by cutoff and effective for the entire alarm window. The case manifest is the replay envelope. A record's availability is the earliest time an operator could consult it. In the retrospective export later rows may exist, but cannot support an answer. For measurements require measured_at ≤ available_at. For assays require collected_at ≤ reported_at ≤ available_at. Use ISO 8601 UTC seconds with a terminal Z. The closed event interval and inclusive availability cutoff are independent tests. An in-window collection with a late result is unusable. An available pre-window collection can explain exclusion only. Make the register complete for each case through its cutoff so absence can support abstention.

## Synthetic design parameters for review

Assume a steady-state column with one feed, distillate and bottoms as the only external products, negligible accumulation and no side draw, loss or reaction. Internal vapor and reflux do not enter the overall balance. Use near-atmospheric absolute pressure (1.0–1.15 bar), top temperature 78–85 °C, feed 90–110 kmol/h, distillate 30–45, bottoms 50–80, reflux 45–90 and internal vapor 75–135 kmol/h. Generate mutually consistent operating points first, then apply documented measurement deviations. These are fixture design ranges. For a total condenser under the stated simplifying assumptions choose internal vapor consistent with reflux plus distillate where applicable.

Propose a distillate specification of 0.85 ethanol mole fraction, assay/prediction design range 0.80–0.89 and a physical flow tolerance of 2.0 kmol/h. Purities must lie in [0,1]. For each shift use a distinct date, e.g. 2026-04-07 through 2026-04-09, with alarm 08:00:00Z–08:10:00Z and cutoff 08:20:00Z. Take one synchronized snapshot per minute. Review these values as synthetic scenario settings before freezing data. Confirm pressure basis, condenser assumptions, sample turnaround, check independence and ranges with the domain reviewer.

## Selection and comparison

Select the latest eligible valid telemetry snapshot with all seven channels present. Reject fixtures with a tied timestamp or no such row. Compute the physical status using exact decimal inputs and inclusive tolerance. Use absolute error ≤0.001 kmol/h only to compare the submitted numeric gap. Never round the reference gap before deciding its physical status.

For each shift permit at most one eligible quality conclusion and at most one independently supported biased meter. Reject contradictory fixtures during data validation. The specification comparison uses the assay at the specified sampling point. A compliant sample supports a conclusion about that sample alone. A low prediction triggers investigation. A large overall gap establishes inconsistency among measurements and cannot localize a meter.

## Output and alternatives

All keys in the task instruction are mandatory. Optional keys are absent in this revision. Empty evidence lists and a null meter have explicit meanings. An unresolved quality claim cites the effective specification with no qualifying assay. The separate exclusion list records the applicable pre-window assay. Only check records can support meter attribution. For a supported bias, inspect and verify are equivalent next checks. For unresolved purity, fresh sampling with or without flow verification is acceptable. For a measured excursion, request process investigation.

Compare case membership and evidence groups as unordered sets while rejecting duplicates. Accept reordered keys, whitespace, equivalent JSON numeric representations and alternative equally sufficient eligible evidence where the selection policy permits it. Reject malformed JSON, duplicate keys, nonfinite numbers, booleans used as numbers, unknown fields, free-text diagnoses, unidentified IDs, wrong group, unscoped evidence, incomplete coverage and invalid actions. Verifier evaluation uses a trusted immutable copy of the evidence, independent of any agent-written values. Only the JSON artifact crosses into grading.
