"""Acceptance and rejection controls using an independently authored candidate."""

import importlib
import json
from pathlib import Path

import pytest

TASK = Path(__file__).resolve().parents[1] / "tasks/condition-monitoring/ethanol-purity-alarm"


@pytest.fixture
def grader(monkeypatch):
    monkeypatch.syspath_prepend(str(TASK / "tests"))
    return importlib.import_module("verifier")


def manual_answer() -> dict:
    records = []
    # Deliberately use a different case order, citation order and permitted actions.
    for case, alarm, trigger, snapshot, assay, check, historical in (
        ("S-68", "E-8fac76fca6", "E-2e51defa25", "E-f801f3b228", None, None, "E-ad1bf65cb7"),
        ("S-42", "E-fe448afd5f", "E-c6f08ba632", "E-034c118b8e", "E-8da1beeab9", None, None),
        (
            "S-17",
            "E-964da73d32",
            "E-e3d1c0d5af",
            "E-4e6ce4eef3",
            "E-5d7a83ec1f",
            "E-507a277690",
            None,
        ),
    ):
        records.append(
            {
                "case_id": case,
                "asset_id": "DC-01",
                "flow_gap_kmol_h": 1 if case == "S-42" else 5,
                "flow_balance_status": "within_tolerance"
                if case == "S-42"
                else "outside_tolerance",
                "quality_status": {
                    "S-42": "sample_below_spec",
                    "S-17": "sample_meets_spec",
                    "S-68": "unresolved",
                }[case],
                "suspected_meter_id": "FT-103" if check else None,
                "recommended_action": {
                    "S-42": "investigate_process",
                    "S-17": "inspect_identified_meter",
                    "S-68": "collect_fresh_sample_and_verify_flows",
                }[case],
                "evidence": {
                    "asset": ["E-872491a30d"],
                    "context": [trigger, alarm],
                    "flow": ["E-2a31aefa26", snapshot],
                    "quality": ([assay] if assay else []) + ["E-a8792157cb"],
                    "meter": [check] if check else [],
                    "excluded_assays": [
                        {"evidence_id": historical, "reason": "collected_before_alarm"}
                    ]
                    if historical
                    else [],
                },
            }
        )
    return {"cases": records, "schema_version": "1.0"}


@pytest.mark.parametrize("number", ["1", "1e0", "1.000999", "1.001", "0.999"])
def test_independently_valid_submission(grader, tmp_path, number):
    candidate = manual_answer()
    path = tmp_path / "answer.json"
    path.write_text(
        json.dumps(candidate).replace('"flow_gap_kmol_h": 1,', f'"flow_gap_kmol_h": {number},')
    )
    assert grader.run(path, tmp_path / "logs") == 0
    assert (tmp_path / "logs/reward.txt").read_text().strip() == "1"
    report = json.loads((tmp_path / "logs/diagnostics.json").read_text())
    assert all(all(v["checks"].values()) for v in report["cases"].values())


# Paths select a case in the independently authored order above.
MUTATIONS = [
    (0, "suspected_meter_id", "FT-103", "meter_attribution"),
    (0, "evidence.quality", ["E-a8792157cb", "E-ad1bf65cb7"], "lab_support"),
    (0, "quality_status", "sample_meets_spec", "sample_decision"),
    (0, "evidence.meter", ["E-55ceaf94f0"], "instrument_support"),
    (0, "evidence.excluded_assays", [], "historical_exclusions"),
    (
        0,
        "evidence.excluded_assays",
        [{"evidence_id": "E-2c24e12aad", "reason": "collected_before_alarm"}],
        "historical_exclusions",
    ),
    (
        0,
        "evidence.excluded_assays",
        [{"evidence_id": "E-ad1bf65cb7", "reason": "reported_too_late"}],
        "schema_violation",
    ),
    (1, "evidence.quality", ["E-a8792157cb", "E-0000000000"], "known_evidence"),
    (1, "evidence.quality", ["E-a8792157cb", "E-5d7a83ec1f"], "shift_scope"),
    (1, "evidence.quality", ["E-a8792157cb", "E-c6f08ba632"], "lab_support"),
    (1, "evidence.quality", ["E-a8792157cb"], "lab_support"),
    (1, "evidence.asset", [], "asset_evidence"),
    (1, "evidence.context", ["E-fe448afd5f", "E-66f84f3f06"], "alarm_trigger"),
    (2, "evidence.flow", ["E-2a31aefa26", "E-c851863654"], "flow_evidence"),
    (2, "flow_gap_kmol_h", 0.2, "observed_gap"),
    (2, "flow_gap_kmol_h", 5000, "observed_gap"),
    (1, "flow_gap_kmol_h", 1.00101, "observed_gap"),
    (2, "flow_balance_status", "within_tolerance", "physical_class"),
    (2, "evidence.meter", [], "instrument_support"),
    (2, "suspected_meter_id", "FT-104", "meter_attribution"),
    (2, "asset_id", "DC-02", "asset_identity"),
    (2, "recommended_action", "investigate_process", "operator_action"),
    (2, "recommended_action", "replace_reboiler", "schema_violation"),
    (2, "diagnosis", "reboiler failure", "schema_violation"),
    (1, "flow_gap_kmol_h", True, "schema_violation"),
    (1, "flow_gap_kmol_h", "1.0", "schema_violation"),
    (1, "flow_gap_kmol_h", -1, "schema_violation"),
    (1, "evidence.asset", ["E-872491a30d", "E-872491a30d"], "duplicate_citation"),
    (0, "case_id", "S-42", "duplicate_or_unknown_or_missing_case"),
    (0, "case_id", "invented", "duplicate_or_unknown_or_missing_case"),
]


def reject(grader, tmp_path, payload: bytes | None, reason: str):
    path, logs = tmp_path / "answer.json", tmp_path / "logs"
    if payload is not None:
        path.write_bytes(payload)
    assert grader.run(path, logs) == 0
    assert (logs / "reward.txt").read_text().strip() == "0"
    report = json.loads((logs / "diagnostics.json").read_text())
    failures = [k for v in report["cases"].values() for k, ok in v["checks"].items() if not ok]
    assert not report["passed"]
    assert reason in failures or any(reason in error for error in report["errors"]), report


@pytest.mark.parametrize("control", ["imbalance_only", "historical_certification"])
def test_maintainer_negative_controls(grader, tmp_path, control):
    candidate = manual_answer()
    shift = candidate["cases"][0]
    if control == "imbalance_only":
        shift["suspected_meter_id"] = "FT-103"
        shift["evidence"]["meter"] = ["E-f801f3b228"]  # genuine imbalanced snapshot
        reject(grader, tmp_path, json.dumps(candidate).encode(), "instrument_support")
    else:
        shift["quality_status"] = "sample_meets_spec"
        shift["evidence"]["quality"].append("E-ad1bf65cb7")
        shift["evidence"]["excluded_assays"] = []
        reject(grader, tmp_path, json.dumps(candidate).encode(), "lab_support")


@pytest.mark.parametrize(
    ("failure", "status"),
    [
        (PermissionError("output unavailable"), "infrastructure_error"),
        (RuntimeError("injected implementation failure"), "verifier_error"),
    ],
)
def test_execution_failure_is_unscored(grader, tmp_path, monkeypatch, failure, status):
    def fail(_path):
        raise failure

    monkeypatch.setattr(grader, "grade", fail)
    assert grader.run(tmp_path / "answer.json", tmp_path) != 0
    assert json.loads((tmp_path / "diagnostics.json").read_text())["status"] == status
    assert not (tmp_path / "reward.txt").exists()


@pytest.mark.parametrize(("index", "field", "replacement", "reason"), MUTATIONS)
def test_claim_mutations(grader, tmp_path, index, field, replacement, reason):
    candidate = manual_answer()
    parent = candidate["cases"][index]
    *ancestors, name = field.split(".")
    for key in ancestors:
        parent = parent[key]
    parent[name] = replacement
    reject(grader, tmp_path, json.dumps(candidate).encode(), reason)


@pytest.mark.parametrize(
    ("variant", "reason"),
    [
        ("absent", "missing_answer"),
        ("empty", "empty_answer"),
        ("truncated", "malformed_json"),
        ("duplicate_key", "duplicate_json_key"),
        ("oversize", "file_too_large"),
        ("nonutf8", "malformed_json"),
        ("nan", "nonfinite_number"),
        ("inf", "nonfinite_number"),
        ("missing_case", "schema_violation"),
        ("missing_field", "schema_violation"),
        ("version", "schema_violation"),
        ("all_low", "sample_decision"),
        ("beyond_exact_tol", "observed_gap"),
    ],
)
def test_document_mutations(grader, tmp_path, variant, reason):
    candidate = manual_answer()
    if variant == "missing_case":
        candidate["cases"].pop()
    elif variant == "missing_field":
        del candidate["cases"][0]["quality_status"]
    elif variant == "version":
        candidate["schema_version"] = "unknown"
    elif variant == "all_low":
        for row in candidate["cases"]:
            row["quality_status"] = "sample_below_spec"
    payload = json.dumps(candidate).encode()
    raw = {
        "absent": None,
        "empty": b" ",
        "truncated": payload[:-2],
        "duplicate_key": payload.replace(b'"cases":', b'"cases": [], "cases":', 1),
        "oversize": payload.ljust(65537, b" "),
        "nonutf8": b"\xff",
        "nan": payload.replace(b'"flow_gap_kmol_h": 1,', b'"flow_gap_kmol_h": NaN,'),
        "inf": payload.replace(b'"flow_gap_kmol_h": 1,', b'"flow_gap_kmol_h": Infinity,'),
        "beyond_exact_tol": payload.replace(
            b'"flow_gap_kmol_h": 1,', b'"flow_gap_kmol_h": 1.001000000000000000000000000000001,'
        ),
    }
    reject(grader, tmp_path, raw.get(variant, payload), reason)


@pytest.mark.parametrize(
    ("field", "value"),
    [("quality_status", None), ("evidence", [{"asset": []}]), ("flow_gap_kmol_h", 0.998999)],
)
def test_phase4_fixed_controls(grader, tmp_path, field, value):
    candidate = manual_answer()
    candidate["cases"][1][field] = value
    reason = "observed_gap" if field == "flow_gap_kmol_h" else "schema_violation"
    reject(grader, tmp_path, json.dumps(candidate).encode(), reason)
