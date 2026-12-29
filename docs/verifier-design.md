# Local grading for DC-01

Answer contract 1.0, dataset revision 1.0, Harbor 0.25.0. The [operator instruction](../tasks/condition-monitoring/ethanol-purity-alarm/instruction.md) and [public JSON Schema](../tasks/condition-monitoring/ethanol-purity-alarm/environment/answer.schema.json) define the submission. The instruction supplies semantic rules that structural JSON Schema cannot express.

## Independence and trust

The oracle reads public CSV/JSON only, discovers cases, joins their evidence and writes a deterministic answer sorted by case ID. The verifier parses timestamps and decimal numbers from its own snapshot and derives allowable claims and supporting records independently. Neither implementation imports the other. Both use the Python standard library. The fixture validator checks input quality separately.

The private build context is the task's `tests/` directory. Its `reference/sha256.json` contains the nine revision 1.0 digests copied from the [reviewed record](validation-plan.md#revision-10-verification-record). Each adjacent evidence file is a byte copy of its public counterpart. The verifier hashes the exact bytes it parses before looking at the submission. Only the trusted deployment supplies this directory. The CLI takes no reference path. The release-file regression checks both copies against the review document, checks the complete agent input inventory and compares the public schema to the export of `tests/answer_contract.py`. For a reviewed future revision, copy the reviewed bytes into both contexts and update the manifest only after independently recording the new digests.

## Observable requirements

| Requirement | Artifact field or record | Diagnostic predicate |
| --- | --- | --- |
| Format and completeness | UTF-8 JSON up to 65,536 bytes; closed objects, exact version, one entry per manifest case | schema, case_completeness |
| Correct scope | asset ID and every citation | asset_identity, known_evidence, asset_scope, shift_scope, available_by_cutoff |
| Asset and trigger | Registry, alarm and linked low prediction | asset_evidence, alarm_trigger |
| Balance | Latest eligible synchronized row plus policy; observed decimal gap within ±0.001 inclusive; class from unrounded reference | flow_evidence, observed_gap, physical_class |
| Sample quality | Effective specification and one or more concordant eligible assays, or specification alone for abstention | sample_decision, lab_support |
| Historical assay | Every eligible exclusion with collection before the window and report during it | historical_exclusions |
| Meter claim | External meter and independently linked check, matching tag, observed reading, units, method, time and discrepancy above 0.5 | meter_attribution, instrument_support |
| Advisory follow-up | One of the actions allowed for the independently established findings | operator_action |

Exactly one binary reward covers all shifts. Required citations are compared as sets. Duplicate references within a group fail. Exclusions carry the controlled reason `collected_before_alarm`. Missing eligible lab evidence requires abstention. Conflicting eligible decisions, ambiguous latest telemetry or multiple discrepant external meters are invalid trusted scenarios for this contract. Numerical answer tolerance never changes the physical class.

## Execution

From the repository root in PowerShell, with the existing local Python environment:

```powershell
$t = 'tasks/condition-monitoring/ethanol-purity-alarm'
$p = '.\.venv\Scripts\python.exe'
& $p "$t/solution/solve.py" --data "$t/environment/data" --output output/review/answer.json
& $p "$t/tests/verifier.py" --answer output/review/answer.json --logs output/review/logs
Get-Content output/review/logs/reward.txt
Get-Content output/review/logs/diagnostics.json
& $p -m pytest -q tests/test_reference_solution.py tests/test_verifier_controls.py
```

Use a dedicated log directory per run. In Linux, `solution/solve.sh` defaults to reading `/app/data` and writing `/app/output/answer.json`. `tests/test.sh` reads that artifact and writes under `/logs/verifier`. Preserve LF and executable mode 0755 for both entry points. Phase 5 must place the public schema at `/app/answer.schema.json`, build the agent from `environment/` alone and build the offline verifier from `tests/` alone. Deliver the oracle only during oracle trials.

Reward 1 requires complete coverage and every predicate true. Graded incorrect, missing and malformed answers receive 0 and normal verifier exit. Diagnostics identify per-shift failed predicates or structural reasons such as `duplicate_json_key`, `schema_violation` and `file_too_large`. Missing/corrupted trusted files yield `trusted_reference_error`; an unexpected grading bug yields `verifier_error`; filesystem or transport failures are infrastructure issues. Errors exit nonzero without a valid reward. Failure to write logs may only appear on stderr. An absent answer after successful transport is a no-op failure; Harbor must report a transport exception at the infrastructure layer.

## Local evidence

Three clean oracle executions produced identical answer bytes (SHA-256 `536c2e93a3803b89a3e13c107cf896136803549538d53d387ad0ab230efd6c0e`) and rewards 1/1/1. Missing output scored 0. Five independent valid submission variants passed and all 45 invalid controls failed, including both maintainer controls. These counts cover the fixed-snapshot submission tests. Additional tests repin a disposable trusted copy for renamed IDs, reversed rows and boundary conditions. Corrupt, missing and contradictory trusted inputs are unscored.

A fixed public fixture can be memorized. These controls establish behavior on tested submissions. Generalization requires held-out cases. Scientific interpretation remains bounded by the [industrial audit](industrial-audit.md). Native builds, isolation tests and official oracle/no-op trials are later integration work.
