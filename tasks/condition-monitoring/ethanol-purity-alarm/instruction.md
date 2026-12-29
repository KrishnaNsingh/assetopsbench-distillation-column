# Investigate the DC-01 alarm

Review each shift listed in `/app/data/cases.json`. For each low predicted ethanol purity alarm, determine what the available evidence establishes about the **sampled distillate during the alarm window**. Report the overall molar flow gap, any independently supported meter discrepancy and the next operator check. This is a read-only investigation of synthetic historical records. Write one UTF-8 JSON file to `/app/output/answer.json`. The time budget is 600 seconds on two CPUs with 2048 MB of memory.

Use the records for the indicated asset and case. The data directory supplies the tag dictionary, specification, flow policy, telemetry snapshots, recorded predictions, lab assays and independent meter checks. Use UTC. An observation qualifies when its event time is between alarm start and end, including both endpoints, and its availability time is at or before the decision cutoff. For an assay use collection time for the event and require both report and availability by cutoff. Only a valid independent distillate assay establishes sample quality. A value equal to the minimum meets specification. Scope each finding to the sampled product. A reported pre-window assay can explain an exclusion.

Use the latest valid, complete, contemporaneous in-window telemetry row available by cutoff. Use the feed, distillate and bottoms rates in that row in kmol/h. Calculate `abs(feed - distillate - bottoms)`. A value equal to the physical tolerance is within tolerance. Name a meter only if a valid independent in-window check available by cutoff identifies the bias. Limit your diagnosis to these observations.

The data directory contains one cutoff snapshot per listed shift in common tables. `cases.json` links each shift to its alarm, asset, specification and flow policy. `alarms.json` links the trigger by `prediction_id`. CSV `valid=true` designates a usable observation. Use `assets.json` for the overhead sampling point and tag units. Pressures are absolute, temperatures are °C, rates share a molar basis, and product purity is mole fraction. Under steady operation with negligible accumulation, one feed and two external products, internal reflux and vapor are outside the overall molar balance.

Use `measured_at` for telemetry and instrument comparisons. A check compares the tagged meter to an independent transfer standard on the same stream at the instant of its linked `telemetry_id`. A discrepancy requires an absolute difference strictly greater than `allowable_difference_kmol_h`. A check on a different tag cannot identify an external meter fault. For the laboratory use `collected_at`, `reported_at` and `available_at` separately. The two alarm endpoints and cutoff are inclusive. The completed alarm log has its own availability time. Historical results reported before the alarm do not belong in `excluded_assays`. Treat each shift independently, with complete published registers through its cutoff. The fixture supplies a unique latest valid complete flow row. Do not interpolate, average rows or substitute a reference rate into the reported flow gap.

For this column, FT-105 measures overhead vapor entering the total condenser. FT-104 measures liquid reflux leaving it. The other condenser outlet is distillate. The temperature channel provides top-section operating context. Determine sample quality from eligible assays.

## Answer format

Return a regular UTF-8 JSON file of at most 65,536 bytes. Use exactly two top-level keys: `schema_version` (the string `"1.0"`) and `cases` (one object for each of the three manifest shifts, each exactly once). Include every field below. Unknown properties, duplicate keys, nonfinite numbers and duplicate references within a group are invalid. Case, property and citation order have no significance. The structural JSON Schema is supplied at `/app/answer.schema.json`.

| Field | Value |
| --- | --- |
| case_id, asset_id | Identifiers from the case manifest |
| quality_status | `sample_below_spec`, `sample_meets_spec` or `unresolved` |
| flow_gap_kmol_h | Finite nonnegative JSON number, within 0.001 kmol/h absolute of the calculated value |
| flow_balance_status | `within_tolerance` or `outside_tolerance`, evaluated on the original measurements |
| suspected_meter_id | Exact checked meter ID, or JSON null if unidentified |
| recommended_action | One of the actions defined below |
| evidence | Object with the six arrays below |

| Evidence group | Required contents |
| --- | --- |
| `asset` | The linked asset record ID. |
| `context` | The linked alarm ID and the specific prediction ID it names as its trigger. |
| `flow` | The selected synchronized telemetry record ID and the linked flow-policy ID. |
| `quality` | The effective specification ID plus one or more qualifying assay IDs when available. If none qualifies, cite only the specification and report `unresolved`. The fixture requires concordant eligible assay decisions. |
| `excluded_assays` | One object for **every** valid overhead assay collected before the alarm and reported during it, available by cutoff. Use exactly `{"evidence_id":"<record ID>","reason":"collected_before_alarm"}` for each. |
| `meter` | One or more independently qualifying check IDs for the named external meter, or an empty array with a null meter. Only a linked feed, distillate or bottoms comparison that exceeds its allowance supports identification here. |

Use empty arrays for groups without applicable evidence. The meter and sample findings are independent. Do not attribute the model alarm to an equipment failure. Submit the observed gap as a JSON number in kmol/h; a Boolean or quoted number is invalid. Equivalent numerical representations are allowed. Absolute error up to and including 0.001 kmol/h is accepted only for the numeric answer. The unrounded observed gap determines the physical classification.

Choose the next advisory action by the sample decision. For a confirmed below-minimum sample, use `investigate_process`. For unresolved quality, use `collect_fresh_sample` or `collect_fresh_sample_and_verify_flows`. For a compliant sample with an identified discrepant meter, use `inspect_identified_meter` or `verify_identified_meter`. For a compliant sample without an identified discrepancy, use `verify_flow_measurements` if the flow gap exceeds tolerance, or `continue_monitoring` if flows reconcile.
