"""Marginal decision accuracy on reviewed shifts and 30 S-17 development conditions."""

import csv
import json
from collections import Counter
from decimal import Decimal
from itertools import product

from test_counterfactuals import CHECK, FLOW, LAB, LOW, MEETS, UNKNOWN, snapshot
from test_reference_solution import DATA, PRIVATE, run_grader
from test_verifier_controls import manual_answer


def score(data, case, expected, supported, identified, tally):
    def rows(name):
        with (data / (name + ".csv")).open(newline="") as file:
            return [r for r in csv.DictReader(file) if r["case_id"] == case]

    latest = max(rows("assays"), key=lambda r: r["reported_at"])
    check = rows("instrument_checks")[0]
    triggers = json.loads((data / "alarms.json").read_bytes())
    trigger_id = next(a["prediction_id"] for a in triggers if a["case_id"] == case)
    trigger = next(p for p in rows("predictions") if p["evidence_id"] == trigger_id)
    cutoff_row = next(r for r in rows("telemetry") if r["measured_at"].endswith("10:30:00Z"))
    f, d, b = (
        Decimal(cutoff_row[k]) for k in ("feed_kmol_h", "distillate_kmol_h", "bottoms_kmol_h")
    )
    imbalanced = abs(f - d - b) > 2

    def label(value):
        return LOW if Decimal(value) < Decimal("0.85") else MEETS

    predictions = {
        "always low": LOW,
        "trigger": label(trigger["predicted_ethanol_mole_fraction"]),
        "fresh sample": UNKNOWN,
        "latest report": label(latest["ethanol_mole_fraction"]),
        "shift": {"S-17": MEETS, "S-68": UNKNOWN, "S-42": LOW}[case],
        "gap and tag": LOW
        if not imbalanced
        else MEETS
        if check["meter_id"] == "FT-103"
        else UNKNOWN,
    }
    for name, decision in predictions.items():
        tally[name] += int(decision == expected)
    tally["latest supported"] += int(
        predictions["latest report"] == expected and latest["evidence_id"] == supported
    )
    tally["imbalance identifies meter"] += int(("FT-103" if imbalanced else None) == identified)


def test_shortcut_scores(tmp_path):
    fixed, varied = Counter(), Counter()
    candidate = manual_answer()
    path = tmp_path / "replay.json"
    path.write_text(json.dumps(candidate))
    assert run_grader(PRIVATE / "verifier.py", path, tmp_path / "logs")[0] == "1"
    for row in candidate["cases"]:
        labs = [key for key in row["evidence"]["quality"] if key != "E-a8792157cb"]
        score(
            DATA,
            row["case_id"],
            row["quality_status"],
            next(iter(labs), None),
            row["suspected_meter_id"],
            fixed,
        )
    for i, (quality, residual, meter) in enumerate(
        product(
            [LOW, MEETS, UNKNOWN], ["0", "1.999999", "2", "2.000001", "-2.000001"], [False, True]
        )
    ):
        work = tmp_path / str(i)
        work.mkdir()
        edits = {
            LAB: {"valid": "false"}
            if quality == UNKNOWN
            else {"ethanol_mole_fraction": "0.849999" if quality == LOW else "0.850"},
            FLOW: {"feed_kmol_h": str(95 + Decimal(residual))},
            CHECK: {"reference_rate_kmol_h": "60.500001" if meter else "60.5"},
        }
        data, verifier = snapshot(work, edits)
        score(
            data,
            "S-17",
            quality,
            None if quality == UNKNOWN else LAB,
            "FT-103" if meter else None,
            varied,
        )
        assert run_grader(verifier, path, work / "logs")[0] == "0"
    assert list(fixed.values()) == [1, 1, 1, 2, 3, 3, 2, 2]
    assert list(varied.values()) == [10, 10, 10, 20, 10, 10, 20, 15]
    print(dict(fixed), dict(varied))
