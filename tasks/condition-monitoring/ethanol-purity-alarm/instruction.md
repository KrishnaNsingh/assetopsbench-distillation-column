# Investigate the DC-01 alarm

Review each shift listed in `/app/data/cases.json`. For each low predicted ethanol purity alarm, determine what the available evidence establishes about the **sampled distillate during the alarm window**. Report the overall molar flow gap, any independently supported meter discrepancy and the next operator check. This is a read-only investigation of synthetic historical records. Write one UTF-8 JSON file to `/app/output/answer.json`. The time budget is 600 seconds on two CPUs with 2048 MB of memory.

Use the records for the indicated asset and case. The data directory supplies the tag dictionary, specification, flow policy, telemetry snapshots, recorded predictions, lab assays and independent meter checks. Use UTC. An observation qualifies when its event time is between alarm start and end, including both endpoints, and its availability time is at or before the decision cutoff. For an assay use collection time for the event and require both report and availability by cutoff. Only a valid independent distillate assay establishes sample quality. A value equal to the minimum meets specification. Scope each finding to the sampled product. A reported pre-window assay can explain an exclusion.

Use the latest valid, complete, contemporaneous in-window telemetry row available by cutoff. Use the feed, distillate and bottoms rates in that row in kmol/h. Calculate `abs(feed - distillate - bottoms)`. A value equal to the physical tolerance is within tolerance. Name a meter only if a valid independent in-window check available by cutoff identifies the bias. Limit your diagnosis to these observations.

## Answer format

Return an object with one key, `cases`, an array containing one object per listed case. Include every field below. Each evidence field holds an array of unique record IDs. Array and object order have no significance.

| Field | Value |
| --- | --- |
| case_id, asset_id | Identifiers from the case manifest |
| quality_status | `sample_below_spec`, `sample_meets_spec` or `unresolved` |
| flow_gap_kmol_h | Finite nonnegative JSON number, within 0.001 kmol/h absolute of the calculated value |
| flow_balance_status | `within_tolerance` or `outside_tolerance`, evaluated on the original measurements |
| suspected_meter_id | Exact checked meter ID, or JSON null if unidentified |
| recommended_action | One of `investigate_process`, `verify_identified_meter`, `inspect_identified_meter`, `collect_fresh_sample`, `collect_fresh_sample_and_verify_flows` |
| evidence | Object with the six arrays below |

In `evidence.context`, cite the alarm and its recorded prediction. In `evidence.quality`, cite the effective specification and a qualifying assay when one exists. In `evidence.excluded_assays`, cite available valid distillate assays reported during the window whose collection preceded it. In `evidence.flow`, cite the selected telemetry row and flow policy. In `evidence.meter`, cite a qualifying independent check for any named meter. In `evidence.asset`, cite the asset record. Use empty arrays where a category has no applicable record. Cite only relevant, available evidence. Choose the recommendation supported by your findings. Include only these fields.
