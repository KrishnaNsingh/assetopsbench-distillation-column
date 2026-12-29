# DC-01 evidence contract · revision 1.0

The nine files in `environment/data/` form a synthetic, read-only decision snapshot. The asset registry records `dataset_revision`. Each shift has its own clock and manifest. Filter by case and asset before evaluating time. The [agent instruction](../tasks/condition-monitoring/ethanol-purity-alarm/instruction.md) defines the JSON deliverable.

## Data dictionary

Every row has these four required fields.

| Field | Type and meaning |
| --- | --- |
| evidence_id | Globally unique string consisting of `E-` and ten lowercase hexadecimal digits. Used for joins and citations. |
| asset_id | String, `DC-01`. Shared policies also carry the asset ID. |
| available_at | UTC timestamp of first operator access to this record. For an alarm it refers to the completed interval log. |
| synthetic | Boolean true on every record. Includes lab assays, independent checks and recorded model outputs. |

Shift-specific rows also require `case_id`, a neutral string from the manifest. JSON files contain arrays of records with native numbers and Booleans. CSV has one header and one row per observation, with lowercase Boolean text. All times are ISO 8601 UTC seconds ending in Z. Measurements use finite decimal values. All fields are mandatory and non-null. Duplicate IDs, unexpected keys, invalid flags or incomplete synchronized rows invalidate the fixture. A well-formed row marked `valid=false` cannot support a measurement claim.

| File | Scope / rows | Additional fields and interpretation |
| --- | --- | --- |
| assets.json | Shared / 1 | `asset_type`, `process_description`, `sampling_point_id` (overhead SP-01), `dataset_revision` and `tags`. Tags map each operating channel to an object with an instrument `id` and `unit`. |
| specifications.json | Shared / 1 | `effective_from` (UTC), `stream` (distillate), `minimum_ethanol_mole_fraction` (number), `purity_unit` (mole fraction). |
| flow_policies.json | Shared / 1 | `effective_from`, `tolerance_kmol_h`, `comparison_tolerance_kmol_h`, `selection` (latest_valid_synchronized), `flow_unit` (kmol/h). |
| cases.json | Shift / 3 | `alarm_id`, `asset_record_id`, `specification_id`, `flow_policy_id` reference the corresponding evidence records. `decision_cutoff` sets the inclusive knowledge boundary. |
| alarms.json | Shift / 3 | `start_at`, `end_at`, `prediction_id` and `alarm_type` (low_predicted_purity). The alarm ID is this record’s evidence ID. Resolve the threshold and cutoff through its case. |
| telemetry.csv | Shift / 48 | `measured_at`, `valid` and the seven simultaneous instrument readings listed below. |
| predictions.csv | Shift / 12 | `measured_at`, `predicted_ethanol_mole_fraction`, `source_model_id`. Four predetermined records per shift bracket the logged alarm interval. REC-01 identifies the synthetic estimate series. |
| assays.csv | Shift / 6 | `collected_at`, `reported_at`, `stream`, `sampling_point_id`, `valid`, `ethanol_mole_fraction`. Collection describes the product sampled. Reporting and operator access are later events. |
| instrument_checks.csv | Shift / 3 | `measured_at`, `telemetry_id`, `meter_id`, `method`, `valid`, `observed_rate_kmol_h`, `reference_rate_kmol_h`, `allowable_difference_kmol_h`, `measurement_unit`. The method is a same-stream independent transfer standard. The observed reading must match the tagged field in the linked snapshot. |

The [machine-readable field definitions](../scripts/fixture_schema.py) specify column order and logical types. Decimal input validation permits at most six fractional places; revision 1.0 writes flows and temperature to one place, pressure to two and recorded purities to three. Keep the serialized precision for arithmetic.

| Telemetry field | Tag | Unit | Synthetic operating range |
| --- | --- | --- | --- |
| feed_kmol_h | FT-101 | kmol/h | 90–110 |
| distillate_kmol_h | FT-102 | kmol/h | 30–45 |
| bottoms_kmol_h | FT-103 | kmol/h | 50–80 |
| reflux_kmol_h | FT-104 | kmol/h | 45–90 |
| vapor_kmol_h (overhead vapor entering the total condenser) | FT-105 | kmol/h | 75–135 |
| pressure_bar_abs | PT-101 | bar absolute | 1.00–1.15 |
| top_temperature_c | TT-101 | °C | 78–85 |

## Time and selection

Each shift has 16 snapshots at five-minute intervals from 09:30 through 10:45 UTC. The alarm window is **[10:00, 10:30]**. The completed interval record is issued at 10:31. The decision cutoff is **10:45 inclusive**. This gives pre-alarm history, seven in-window readings and later readings that are known by the decision time. Every published record is available by its own shift’s cutoff. Delayed records used for negative controls exist only in development tests.

- Require measurement ≤ availability. For assays require collection ≤ report ≤ availability. Shared policy and specification must already apply to the window.
- A qualifying assay must have valid status, matching case, asset, overhead collection point and stream, in-window collection, and report and availability by cutoff. An earlier sample reported during the alarm belongs in the exclusion group. An earlier sample also reported before the alarm is background.
- Select the **latest** valid, complete, synchronized telemetry row in the window available by cutoff. Reject missing data and duplicate timestamps during fixture validation. Never assemble a snapshot from different times.
- An eligible meter comparison must match asset, shift, event time, flow tag, unit and linked telemetry. Support a discrepancy only if the absolute observed–reference difference exceeds the stated check tolerance. Use the original three observed flows when reporting the balance.

## Engineering model and generation

Assume one external feed, overhead distillate and bottoms, a common molar basis, negligible accumulation, no side streams and no reaction. The small variation in flow represents successive quasi-steady snapshots. The total condenser returns internal reflux and takes distillate, so overhead vapor equals reflux plus distillate in these fixtures. Pressure and temperature provide operating context. Feed and bottoms compositions are unspecified. The task makes no component-balance, equilibrium or causal inference from these channels.

The generator varies nominal distillate (35.0 kmol/h) and bottoms (65.0 kmol/h) using four repeating decimal offsets and sums those streams to obtain physical feed. It then writes the observed instrument readings. The imbalanced shifts share their operating trace. An independent check can localize a discrepancy. The generating offset is unavailable as operating evidence. Lab and transfer-standard observations are assigned separately. In particular, the portable reference reading is entered independently of the displayed feed-minus-distillate calculation. All values are synthetic.

The product threshold **0.85 mole fraction** places the synthetic assays on either side of a common specification. Equality meets specification. All purities must lie in [0,1]. The physical tolerance **2.0 kmol/h** distinguishes small reconciliation differences from the larger discrepancy at this nominal throughput. Calculate `abs(F - D - B)` with decimal inputs and use `gap <= 2.0` for physical acceptance. The independent check’s **0.5 kmol/h** tolerance applies only to its meter comparison. The separate **0.001 kmol/h** absolute tolerance is for comparing a future submitted number with the reference. All four values are benchmark conventions pending industrial review. The fixture establishes neither plant limits nor measured instrument accuracy.

## Reproduction and answer contract

Use `uv run python -m scripts.generate_fixtures --output PATH` for a fresh build or `--check` to compare the working snapshot. Fixed labels produce stable IDs, rows and headers have deterministic ordering, and UTF-8 files use LF line endings. The generator validates staged files before publication. Compare builds using the reproducibility test in [test_fixture_generation.py](../tests/test_fixture_generation.py).

The answer path, required fields, controlled values, null meter convention, claim-specific evidence arrays and permitted alternative actions are in the [operator instruction](../tasks/condition-monitoring/ethanol-purity-alarm/instruction.md). Array order has no grading significance. Each case is required exactly once. The [offline verifier](verifier-design.md) checks those claims against a digest-pinned fixture copy. The public JSON Schema and the operator instruction define answer version 1.0 independently of the dataset revision. The development validator reads input evidence only.
