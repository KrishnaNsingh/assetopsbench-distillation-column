"""Development snapshots only. Both entry points read their normal on-disk inputs."""

import csv
import hashlib
import json
import shutil
from datetime import UTC, datetime, timedelta
from decimal import Decimal

import pytest
from test_reference_solution import DATA, PRIVATE, SOLVE, execute, run_grader
from test_verifier_controls import manual_answer

LAB = "E-5d7a83ec1f"
FLOW = "E-4e6ce4eef3"
CHECK = "E-507a277690"
TRIGGER = "E-e3d1c0d5af"
ALARM = "E-964da73d32"
SPEC = "E-a8792157cb"
POLICY = "E-2a31aefa26"
LOW, MEETS, UNKNOWN = "sample_below_spec", "sample_meets_spec", "unresolved"


def stamp(seconds):
    return (datetime(2026, 4, 9, 10, tzinfo=UTC) + timedelta(seconds=seconds)).strftime(
        "%Y-%m-%dT%H:%M:%SZ"
    )


def snapshot(tmp_path, edits):
    data = tmp_path / "data"
    shutil.copytree(DATA, data)
    private = tmp_path / "tests"
    shutil.copytree(PRIVATE, private)
    ref = private / "reference"
    manifest = json.loads((ref / "sha256.json").read_bytes())
    seen = set()
    for path in data.iterdir():
        is_csv = path.suffix == ".csv"
        with path.open(encoding="utf-8", newline="") as file:
            rows = list(csv.DictReader(file)) if is_csv else json.load(file)
        for row in rows:
            key = row["evidence_id"]
            if key in edits:
                row.update(edits[key])
                seen.add(key)
        with path.open("w", encoding="utf-8", newline="") as file:
            if is_csv:
                writer = csv.DictWriter(file, fieldnames=rows[0].keys())
                writer.writeheader()
                writer.writerows(reversed(rows))
            else:
                json.dump(rows[::-1], file)
        shutil.copyfile(path, ref / path.name)
        manifest["files"][path.name] = hashlib.sha256(path.read_bytes()).hexdigest()
    assert seen == edits.keys()
    (ref / "sha256.json").write_text(json.dumps(manifest))
    return data, private / "verifier.py"


@pytest.mark.parametrize("program", ["oracle", "verifier"])
@pytest.mark.parametrize(
    "edits",
    [
        {TRIGGER: {"measured_at": stamp(1), "available_at": stamp(1)}},
        {TRIGGER: {"available_at": stamp(-1)}},
        {TRIGGER: {"available_at": stamp(1861)}},
        {ALARM: {"available_at": stamp(1799)}},
        {"E-e2e70b8ea9": {"available_at": stamp(2701)}},
    ],
    ids=[
        "late-trigger-event",
        "access-before-event",
        "trigger-after-log",
        "premature-log",
        "late-manifest",
    ],
)
def test_inconsistent_trigger_timeline(tmp_path, edits, program):
    data, verifier = snapshot(tmp_path, edits)
    answer = tmp_path / "answer.json"
    if program == "oracle":
        execute(SOLVE, "--data", data, "--output", answer, expected=1)
        assert not answer.exists()
    else:
        logs = tmp_path / "logs"
        execute(verifier, "--answer", answer, "--logs", logs, expected=1)
        assert (
            json.loads((logs / "diagnostics.json").read_bytes())["status"]
            == "trusted_reference_error"
        )
        assert not (logs / "reward.txt").exists()


def verify_decision(
    tmp_path, edits, *, quality=MEETS, gap=5, meter=True, flow=FLOW, historical=False
):
    data, verifier = snapshot(tmp_path, edits)
    candidate = manual_answer()
    case = next(c for c in candidate["cases"] if c["case_id"] == "S-17")
    status = "within_tolerance" if gap <= 2 else "outside_tolerance"
    actions = {
        LOW: "investigate_process",
        UNKNOWN: "collect_fresh_sample",
        MEETS: (
            "verify_identified_meter"
            if meter
            else "continue_monitoring"
            if gap <= 2
            else "verify_flow_measurements"
        ),
    }
    case.update(
        quality_status=quality,
        flow_balance_status=status,
        flow_gap_kmol_h=float(gap),
        suspected_meter_id="FT-103" if meter else None,
        recommended_action=actions[quality],
    )
    case["evidence"].update(
        flow=[flow, POLICY],
        quality=[SPEC] if quality == UNKNOWN else [SPEC, LAB],
        meter=[CHECK] if meter else [],
        excluded_assays=[{"evidence_id": LAB, "reason": "collected_before_alarm"}]
        if historical
        else [],
    )
    answer = tmp_path / "answer.json"
    execute(SOLVE, "--data", data, "--output", answer)
    actual = next(c for c in json.loads(answer.read_bytes())["cases"] if c["case_id"] == "S-17")
    for key, value in case.items():
        if key != "evidence":
            assert actual[key] == value
    for group, values in case["evidence"].items():
        assert sorted(actual["evidence"][group], key=str) == sorted(values, key=str)
    answer.write_text(json.dumps(candidate))
    assert run_grader(verifier, answer, tmp_path / "logs")[0] == "1"
    case["quality_status"] = LOW if quality != LOW else MEETS
    answer.write_text(json.dumps(candidate))
    reward, diagnostics = run_grader(verifier, answer, tmp_path / "logs")
    assert reward == "0" and not diagnostics["cases"]["S-17"]["checks"]["sample_decision"]


@pytest.mark.parametrize(
    ("purity", "quality"), [("0.849999", LOW), ("0.850", MEETS), (None, UNKNOWN)]
)
@pytest.mark.parametrize("residual", ["0", "1.999999", "2", "2.000001", "-2.000001"])
@pytest.mark.parametrize(("reference", "meter"), [("60.500001", True), ("60.5", False)])
def test_factorial(tmp_path, purity, quality, residual, reference, meter):
    # Keep the observed bottoms stream at 60 and distillate at 35.
    feed = 95 + Decimal(residual)
    edits = {
        FLOW: {"feed_kmol_h": str(feed)},
        CHECK: {"reference_rate_kmol_h": reference},
        LAB: {"ethanol_mole_fraction": purity} if purity else {"valid": "false"},
    }
    verify_decision(tmp_path, edits, quality=quality, gap=abs(Decimal(residual)), meter=meter)


@pytest.mark.parametrize("center", [0, 1800, 2700])
@pytest.mark.parametrize("offset", [-1, 0, 1])
def test_lab_seconds(tmp_path, center, offset):
    instant = center + offset
    collection = instant if center != 2700 else 300
    report = instant if center == 2700 else max(1800, collection)
    qualifies = 0 <= collection <= 1800 and report <= 2700
    verify_decision(
        tmp_path,
        {
            LAB: {
                "collected_at": stamp(collection),
                "reported_at": stamp(report),
                "available_at": stamp(report),
            }
        },
        quality=MEETS if qualifies else UNKNOWN,
        historical=collection < 0,
    )


@pytest.mark.parametrize("offset", [-1, 0, 1])
@pytest.mark.parametrize("center", [0, 1800])
def test_historical_report_seconds(tmp_path, center, offset):
    report = center + offset
    verify_decision(
        tmp_path,
        {
            LAB: {
                "collected_at": stamp(-300),
                "reported_at": stamp(report),
                "available_at": stamp(2700),
            }
        },
        quality=UNKNOWN,
        historical=0 <= report <= 1800,
    )


@pytest.mark.parametrize("offset", [-1, 0, 1])
@pytest.mark.parametrize("source", [FLOW, CHECK, LAB, ALARM])
def test_availability_seconds(tmp_path, source, offset):
    edits = {source: {"available_at": stamp(2700 + offset)}}
    if source == ALARM and offset == 1:
        data, verifier = snapshot(tmp_path, edits)
        execute(SOLVE, "--data", data, "--output", tmp_path / "answer.json", expected=1)
        execute(
            verifier, "--answer", tmp_path / "answer.json", "--logs", tmp_path / "logs", expected=1
        )
        assert not (tmp_path / "logs/reward.txt").exists()
        return
    late = offset == 1
    verify_decision(
        tmp_path,
        edits,
        quality=UNKNOWN if late and source == LAB else MEETS,
        meter=not (late and source in {FLOW, CHECK}),
        flow="E-ec709eec69" if late and source == FLOW else FLOW,
    )


@pytest.mark.parametrize("offset", [-1, 0, 1])
@pytest.mark.parametrize("center", [0, 1800])
def test_synchronized_measurement_seconds(tmp_path, center, offset):
    event = center + offset
    # Move the existing start reading out of contention to keep a unique latest row.
    edits = {
        "E-1a44c3e0d1": {"valid": "false"},
        FLOW: {"measured_at": stamp(event), "available_at": stamp(2000)},
        CHECK: {"measured_at": stamp(event)},
    }
    verify_decision(
        tmp_path,
        edits,
        meter=0 <= event <= 1800,
        flow=FLOW if 1500 < event <= 1800 else "E-ec709eec69",
    )


@pytest.mark.parametrize(
    "fields",
    [
        {"meter_id": "FT-104"},
        {"meter_id": "FT-101"},
        {"asset_id": "DC-02"},
        {"measurement_unit": "kg/h"},
        {"telemetry_id": "E-ec709eec69"},
        {"reference_rate_kmol_h": "60.499999"},
        {"available_at": stamp(1700)},
        {"valid": "false"},
    ],
)
def test_independent_comparison_scope(tmp_path, fields):
    verify_decision(tmp_path, {CHECK: fields}, meter=False)


@pytest.mark.parametrize(
    "fields",
    [
        {"reported_at": stamp(299)},
        {"available_at": stamp(1499)},
        {"stream": "bottoms"},
        {"sampling_point_id": "SP-02"},
        {"reported_at": stamp(2701), "available_at": stamp(2702)},
    ],
)
def test_lab_eligibility(tmp_path, fields):
    verify_decision(tmp_path, {LAB: fields}, quality=UNKNOWN)


@pytest.mark.parametrize("center", [0, 1860])
@pytest.mark.parametrize("offset", [-1, 0, 1])
def test_trigger_access_seconds(tmp_path, center, offset):
    second = center + offset
    edits = {TRIGGER: {"available_at": stamp(second)}}
    if 0 <= second <= 1860:
        verify_decision(tmp_path, edits)
    else:
        data, verifier = snapshot(tmp_path, edits)
        answer = tmp_path / "answer.json"
        execute(SOLVE, "--data", data, "--output", answer, expected=1)
        execute(verifier, "--answer", answer, "--logs", tmp_path / "logs", expected=1)
        assert not (tmp_path / "logs/reward.txt").exists()


def test_concordant_extras(tmp_path):
    # Turn a background assay into a second eligible assay with the same decision.
    other = "E-2b2dd03509"
    _, verifier = snapshot(
        tmp_path,
        {
            other: {
                "collected_at": stamp(300),
                "reported_at": stamp(900),
                "available_at": stamp(960),
            }
        },
    )
    candidate = manual_answer()
    quality = candidate["cases"][2]["evidence"]
    path = tmp_path / "answer.json"
    for citations in [[LAB], [other], [other, LAB]]:
        quality["quality"] = [SPEC, *citations]
        path.write_text(json.dumps(candidate))
        assert run_grader(verifier, path, tmp_path / "logs")[0] == "1"


@pytest.mark.parametrize("offset", [-1, 0, 1])
def test_trigger_event_relative_to_start(tmp_path, offset):
    edits = {TRIGGER: {"measured_at": stamp(offset), "available_at": stamp(1)}}
    if offset == 0:
        verify_decision(tmp_path, edits)
    else:
        data, verifier = snapshot(tmp_path, edits)
        path = tmp_path / "answer.json"
        execute(SOLVE, "--data", data, "--output", path, expected=1)
        execute(verifier, "--answer", path, "--logs", tmp_path / "logs", expected=1)
        assert not (tmp_path / "logs/reward.txt").exists()


@pytest.mark.parametrize("second", [1800, 1801])
def test_completed_log_available_at_end(tmp_path, second):
    verify_decision(tmp_path, {ALARM: {"available_at": stamp(second)}})
