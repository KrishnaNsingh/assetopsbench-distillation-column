# DC-01 industrial and evidence audit · revision 1.0

**CONDITIONAL GO for Phase 3 development.** The recorded evidence supports the three proposed decisions. Freeze references against the nine reviewed file digests, grade the cited observations and their eligibility, and retain counterfactual controls. A correct label on these fixed shifts alone is weak evidence of general diagnostic skill.

## Evidence inspected

The starting source revision was `fba8ba4f3e9b8b23b36bb50358002780a411d2b5`. All nine evidence files were present as untracked working files. The source commit alone therefore cannot supply the snapshot to a clean checkout. The documented generator can recreate it. For handoff, identify the snapshot by revision and digest; include the reviewed files in the eventual task package.

A separate Python inspection read CSV and JSON directly, using decimal arithmetic and the documented fields. It imported neither the generator nor the validator. It checked 78 globally unique IDs, no duplicate record bodies, complete fields, UTC syntax, numeric and Boolean representations, synthetic flags, units, asset and shift ownership, references, chronological event order within shift and availability by cutoff. All checks passed. Counts were 1 asset, 1 specification, 1 flow policy, 3 manifests, 3 alarms, 48 telemetry rows, 12 predictions, 6 assays and 3 instrument checks. Each shift contributed 25 records. All shared policies were available and effective before the alarms.

The two clean builds and the working snapshot matched all nine historical SHA-256 digests and file contents. Revision **1.0** is retained. [Per-file digest record](validation-plan.md#revision-10-verification-record)

## External and condenser balances

Each shift has 16 synchronized five-minute readings from 09:30 through 10:45 UTC. Seven fall in the closed 10:00–10:30 alarm window. The latest eligible row is 10:30 in each shift. All flows below are in kmol/h. Signed residual means feed minus distillate minus bottoms.

| Shift / selected telemetry ID | Signed min / max, all 16 | Absolute min / max, all 16 | Selected calculation | Eligible quality evidence |
| --- | --- | --- | --- | --- |
| S-42 / E-034c118b8e | +1.0 / +1.0 | 1.0 / 1.0 | 100.0 − 35.0 − 64.0 = +1.0 | Sample below minimum |
| S-17 / E-4e6ce4eef3 | +5.0 / +5.0 | 5.0 / 5.0 | 100.0 − 35.0 − 60.0 = +5.0 | Sample meets minimum |
| S-68 / E-f801f3b228 | +5.0 / +5.0 | 5.0 / 5.0 | 100.0 − 35.0 − 60.0 = +5.0 | Alarm-window purity unresolved |

All three transfer-standard comparisons were taken at 10:30, linked to the correct tag and row, and available at 10:38. In S-17, FT-103 reads 60.0 against 65.2: observed minus reference is −5.2, magnitude 5.2, above the comparison limit of 0.5. Substituting only for diagnosis gives 100 − 35 − 65.2 = −0.2, magnitude 0.2. **The observed gap to report is 5.0.** At that instant the generator’s nominal balanced bottoms is 65.0, observed bias relative to nominal is −5.0, and the independent synthetic comparison is +0.2 relative to nominal. In S-42 and S-68 the check is on internal reflux FT-104: 60.0 − 60.1 = −0.1, within 0.5. Neither check identifies an external meter discrepancy.

The column boundary assumes one feed, two products, negligible accumulation and no side streams. The narrower condenser boundary assumes total condensation, negligible inventory change and no third outlet. Here FT-105 is the overhead vapor **entering the condenser**, and FT-104 is the reflux leaving it. All 48 rows give V − L − D = 0.0 exactly at the stored precision. Zero tolerance is justified for this constructed identity. The original application describes its V at the reboiler, a different location. Its V cannot be substituted into this check without additional assumptions. [Application input definitions](https://github.com/KrishnaNsingh/Distillation-Column-Prediction/tree/2a6119eedfebc7a6e29ae2f7bcb4c7dd1595d48b#-input-parameters)

## Operating domain and scientific limits

| Channel | Allowed fixture range | Observed fixture range | Original application UI range | Public source CSV numeric range |
| --- | ---: | ---: | ---: | ---: |
| Pressure, bar (fixture absolute) | 1.00–1.15 | 1.02 | 0.5–3.0 | 1.01 |
| Top temperature, °C | 78–85 | 79.4 | 60–120 | 77.61–79.17 |
| Feed, kmol/h | 90–110 | 100.0–100.8 | 350–700 | 350–650 |
| Distillate, kmol/h | 30–45 | 35.0–35.4 | 100–500 | 150–350 |
| Bottoms, kmol/h | 50–80 | 60.0–64.4 | 100–500 | 90–450 |
| Reflux, kmol/h | 45–90 | 60.0–60.4 | 300–1,200 | 75–22,500 |
| Vapor, kmol/h (locations differ) | 75–135 | 95.0–95.8 | 600–1,500 | 225–22,650 |

The source CSV has 4,408 rows. The comparison converts T1 from kelvin by subtracting 273.15; 4,150 entries each in L and V parse as numeric using the training script's decimal convention. The table excludes comma-formatted exponent tokens. These are raw numeric extrema before cleaning, resampling and splitting. Source pressure basis was not independently established. The allowed fixture envelopes partly overlap the CSV in pressure, temperature and reflux, but none of the seven **observed** ranges overlaps its corresponding numeric source range. The fixture assays, 0.820–0.890, lie inside the source concentration range 0.53819–0.89176. The recorded model predictions are independently assigned synthetic values. [Source CSV](https://github.com/KrishnaNsingh/Distillation-Column-Prediction/blob/2a6119eedfebc7a6e29ae2f7bcb4c7dd1595d48b/sample_data/dataset_distill.csv) · [Preprocessing](https://github.com/KrishnaNsingh/Distillation-Column-Prediction/blob/2a6119eedfebc7a6e29ae2f7bcb4c7dd1595d48b/model_training_script.py)

Across all snapshots, L/D = 1.7062–1.7143, D/F = 0.3500–0.3512 and L/V = 0.6305–0.6316 (rounded). These splits are positive and compatible with the specified flow boundaries. A hypothetical component-balance feasibility check uses nominal F/D/B = 100/35/65 and assumes bottoms ethanol mole fraction 0.020. For distillate 0.820, ethanol leaving is 28.70 + 1.30 = 30.00 kmol/h, requiring feed fraction 0.3000. For distillate 0.890 it is 31.15 + 1.30 = 32.45, requiring 0.3245. Both are possible compositions. Neither feed nor bottoms composition was measured.

At 101.3 kPa, ethanol–water equilibrium data put the azeotrope near ethanol mole fraction 0.894 and 78.15 °C. The fixture’s highest assay of 0.890 approaches that composition from below. FT-105 is a flow tag; the 79.4 °C reading is a top-section temperature at nominal column pressure 102 kPa. It is warmer than the tabulated ethanol-rich equilibrium region. The small pressure difference, unspecified sensor location relative to the vapor outlet and absence of a local pressure/temperature pair limit this comparison. Treating 79.4 °C as an exact equilibrium endpoint for either assay is unsupported. The fixture establishes arithmetic and sample-level measurement reasoning; it does not establish minimum reflux, achievable stage efficiency, heat duties or a validated separation trajectory. [University of Maribor, Stagewise Processes, Table A2](https://www.fkkt.um.si/egradiva/fajli/english/StagewiseProcesses.pdf#page=69)

## Decision-time audit

All six assays have valid flags, asset DC-01 and overhead point SP-01. Times are UTC on the date of their own shift. Collection describes the sample. Report and first availability must both be at or before 10:45.

| Shift / date in April 2026 | Assay ID | Collection / report / availability | Fraction | Permitted use |
| --- | --- | --- | ---: | --- |
| S-42 / 7 | E-52850db77e | 09:30 / 09:50 / 09:52 | 0.870 | Background |
| S-42 / 7 | E-8da1beeab9 | 10:05 / 10:25 / 10:28 | 0.820 | Eligible |
| S-17 / 9 | E-2b2dd03509 | 09:30 / 09:50 / 09:52 | 0.870 | Background |
| S-17 / 9 | E-5d7a83ec1f | 10:05 / 10:25 / 10:28 | 0.890 | Eligible |
| S-68 / 8 | E-2c24e12aad | 09:30 / 09:50 / 09:52 | 0.870 | Background |
| S-68 / 8 | E-ad1bf65cb7 | 09:55 / 10:25 / 10:28 | 0.890 | Cite only as excluded historical evidence |

Each recorded trigger is 0.810 at 10:00; the completed interval log is available at 10:31. No record for a shift is available after its cutoff. Because all three snapshots share files, later dates are visible as *other shifts*. A per-case/asset join remains essential. Late-result controls are constructed outside the agent environment.

The physical criterion includes 2.0 kmol/h; 2.0001 is outside even though its difference from 2.0 is less than 0.001. A meter discrepancy requires a difference strictly above 0.5. Sample purity 0.849999 is below minimum; 0.850000 and 0.850001 meet it. The future numeric comparison contract includes an absolute error of 0.001 and excludes 0.001001. Development controls exercise those boundaries on exact decimal values. They do not grade submissions.

## Findings, controls and Phase 3 gates

| Severity | Confirmed finding | Correction or disposition |
| --- | --- | --- |
| Medium | The stand-alone discrepancy predicate accepted a mol/h record as though it were kmol/h. The full validator already rejected this input. | Check measurement basis, method and positive allowance before comparing. Keep the separate same-row/tag association check. |
| Medium | An instrument limit edited from 0.5 to 0.6 passed revision 1.0 validation. | Enforce the published revision-specific 0.5 limit. |
| Medium | Dropping the pre-alarm prediction from all shifts passed the equal-count check. | Check each register against its published per-shift size. Byte-level drift checking still checks exact content. |
| Low | The source application's V location and this task's FT-105 could be confused. | Define the condenser inlet explicitly in the data contract and operator instruction. |
| Release dependency | The nine local files are outside the current Git commit. | Verify a clean packaged checkout against the digest record before submitting a source SHA. |

The original 68 tests passed. On first execution, three of the 17 new controls failed and reproduced the three code findings. The corrected suite passes all 85. The counterfactuals pair balanced flows with an eligible compliant sample and imbalanced flows with an eligible low sample; exercise an in-tolerance FT-103 check, wrong unit and wrong asset; distinguish historical, late-reported and late-available assays; and accept a valid sample exactly at minimum. Time tests include exact endpoints and one-second offsets. Existing controls reject invalid chronology and ambiguous latest telemetry; a new on-disk control rejects conflicting eligible samples. [Development controls](../tests/test_industrial_audit.py)

**Shortcut exposure.** The inspected agent inputs contain the nine evidence tables. Their filenames, metadata and descriptions carry no case diagnosis or grader, and every shift has the same counts. Stable labels produce deterministic evidence IDs. The IDs serve as join keys, not secrecy controls: the public generator and fixed cases allow a lookup to be memorized. File order is S-17, S-42, S-68; date order is S-42, S-68, S-17. Neither ordering is a legitimate process signal.

- Always trusting the low model trigger gets only S-42 quality right. Using the latest reported assay gets two sample decisions right and incorrectly certifies S-68.
- Equating an imbalance with off-spec product misses the measured excursion and misclassifies both imbalanced shifts. Naming the bottoms meter for every imbalance gets S-17 right by coincidence and overclaims in S-68.
- FT-103 uniquely occurs in S-17. Its tag alone identifies that fixed case; FT-104 alone cannot distinguish S-42 from S-68. Combining tag and gap can identify all three. A gap is constant within each shift, so the correct number alone also cannot establish that the selected row was used.
- Phase 3 should require the actual scoped assay or exclusion, the independently linked meter comparison and the selected telemetry ID. Use renamed/reordered and value-swapped development controls to test the future grader. A memorized complete answer can still pass a fixed public task. Claims about generalization will need independently held-out material and trials.

**Domain-review questions.** Confirm pressure basis and the temperature sensor’s location relative to the overhead outlet; confirm that the assumed throughput, near-azeotropic assay and reflux rate fit the intended column and feed condition; review the simulated transfer standard’s comparability and the laboratory turnaround. These assumptions bound the industrial interpretation. They do not prevent implementation of a grader for this documented synthetic task. The review objective and evidence gates come from [proposal #707](https://github.com/ibm-foundation/AssetOpsBench/issues/707), the [fixture request](https://github.com/ibm-foundation/AssetOpsBench/issues/707#issuecomment-7724233765), the [decision-cutoff guidance](https://github.com/ibm-foundation/AssetOpsBench/issues/707#issuecomment-8013009514), the [authoring guide](https://github.com/ibm-foundation/AssetOpsBench/blob/0b73f2ec39731d33e78cf61139af5dc46b5afc85/docs/scenario-contributions/authoring.md) and the [review rubric](https://github.com/ibm-foundation/AssetOpsBench/blob/0b73f2ec39731d33e78cf61139af5dc46b5afc85/docs/scenario-contributions/implementation-rubric.toml).
