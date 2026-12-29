"""Reference investigation using only the operator's public snapshot."""

import argparse
import csv
import json
from decimal import Decimal
from pathlib import Path
from typing import Any

type Record = dict[str, Any]


def load_data(directory: Path) -> dict[str, list[Record]]:
    tables = {}
    for name in ("assets", "cases", "alarms", "specifications", "flow_policies"):
        tables[name] = json.loads(
            (directory / f"{name}.json").read_text(encoding="utf-8"), parse_float=Decimal
        )
    for name in ("telemetry", "predictions", "assays", "instrument_checks"):
        with (directory / f"{name}.csv").open(encoding="utf-8", newline="") as file:
            tables[name] = list(csv.DictReader(file))
    return tables


def investigate(case: Record, tables: dict[str, list[Record]]) -> Record:
    cutoff = case["decision_cutoff"]
    if case["available_at"] > cutoff:
        raise ValueError("case manifest unavailable at decision cutoff")

    def records(table: str) -> list[Record]:
        return [
            r
            for r in tables[table]
            if r["asset_id"] == case["asset_id"]
            and r.get("case_id", case["case_id"]) == case["case_id"]
            and r["available_at"] <= cutoff
        ]

    def linked(table: str, identifier: str) -> Record:
        (row,) = (r for r in records(table) if r["evidence_id"] == identifier)
        return row

    alarm = linked("alarms", case["alarm_id"])
    start, end = alarm["start_at"], alarm["end_at"]
    asset = linked("assets", case["asset_record_id"])
    spec = linked("specifications", case["specification_id"])
    policy = linked("flow_policies", case["flow_policy_id"])
    prediction = linked("predictions", alarm["prediction_id"])
    minimum = spec["minimum_ethanol_mole_fraction"]
    if (
        spec["effective_from"] > start
        or policy["effective_from"] > start
        or prediction["measured_at"] != start
        or not start <= prediction["available_at"] <= alarm["available_at"]
        or not start <= end <= alarm["available_at"] <= cutoff
        or Decimal(prediction["predicted_ethanol_mole_fraction"]) >= minimum
    ):
        raise ValueError("inconsistent policies or alarm trigger")

    # The public contract uses fixed-width UTC timestamps, sortable as strings.
    snapshots = {
        r["evidence_id"]: r
        for r in records("telemetry")
        if r["valid"] == "true"
        and start <= r["measured_at"] <= end
        and r["measured_at"] <= r["available_at"]
        and all(r.get(k) for k in asset["tags"])
    }
    latest = max(r["measured_at"] for r in snapshots.values())
    (reading,) = (r for r in snapshots.values() if r["measured_at"] == latest)
    external = ("feed_kmol_h", "distillate_kmol_h", "bottoms_kmol_h")
    feed, distillate, bottoms = (Decimal(reading[k]) for k in external)
    gap = abs(feed - (distillate + bottoms))
    balanced = gap <= policy["tolerance_kmol_h"]

    assays = []
    excluded = []
    for sample in records("assays"):
        collection, report = sample["collected_at"], sample["reported_at"]
        if (
            sample["valid"] != "true"
            or sample["stream"] != spec["stream"]
            or sample["sampling_point_id"] != asset["sampling_point_id"]
            or not collection <= report <= sample["available_at"]
        ):
            continue
        if start <= collection <= end:
            assays.append(sample)
        elif collection < start <= report <= end:
            excluded.append(
                {"evidence_id": sample["evidence_id"], "reason": "collected_before_alarm"}
            )
    decisions = {Decimal(r["ethanol_mole_fraction"]) < minimum for r in assays}
    if len(decisions) > 1:
        raise ValueError("conflicting eligible assays")
    quality = "unresolved"
    if decisions:
        quality = "sample_below_spec" if decisions.pop() else "sample_meets_spec"

    checks = []
    tag_fields = {asset["tags"][field]["id"]: field for field in external}
    for check in records("instrument_checks"):
        snapshot = snapshots.get(check["telemetry_id"])
        field = tag_fields.get(check["meter_id"])
        if not snapshot or not field or check["valid"] != "true":
            continue
        if (
            check["measured_at"] != snapshot["measured_at"]
            or check["measured_at"] > check["available_at"]
            or check["method"] != "independent_transfer_standard"
            or check["measurement_unit"] != asset["tags"][field]["unit"]
            or Decimal(check["allowable_difference_kmol_h"]) != Decimal("0.5")
        ):
            continue
        observed = Decimal(check["observed_rate_kmol_h"])
        delta = abs(observed - Decimal(check["reference_rate_kmol_h"]))
        if observed == Decimal(snapshot[field]) and delta > Decimal(
            check["allowable_difference_kmol_h"]
        ):
            checks.append(check)
    meters = {r["meter_id"] for r in checks}
    if len(meters) > 1:
        raise ValueError("multiple discrepant external meters")
    meter = next(iter(meters), None)
    if quality == "unresolved":
        action = "collect_fresh_sample"
    elif quality == "sample_below_spec":
        action = "investigate_process"
    elif meter:
        action = "verify_identified_meter"
    else:
        action = "continue_monitoring" if balanced else "verify_flow_measurements"
    return {
        "case_id": case["case_id"],
        "asset_id": asset["asset_id"],
        "quality_status": quality,
        "flow_gap_kmol_h": float(gap),
        "flow_balance_status": "within_tolerance" if balanced else "outside_tolerance",
        "suspected_meter_id": meter,
        "recommended_action": action,
        "evidence": {
            "asset": [asset["evidence_id"]],
            "context": [alarm["evidence_id"], prediction["evidence_id"]],
            "flow": [reading["evidence_id"], policy["evidence_id"]],
            "quality": [spec["evidence_id"], *sorted(r["evidence_id"] for r in assays)],
            "excluded_assays": sorted(excluded, key=lambda r: r["evidence_id"]),
            "meter": sorted(r["evidence_id"] for r in checks),
        },
    }


def solve(data: Path, output: Path) -> None:
    tables = load_data(data)
    cases = sorted(tables["cases"], key=lambda row: row["case_id"])
    answer = {"schema_version": "1.0", "cases": [investigate(c, tables) for c in cases]}
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(
        json.dumps(answer, indent=2, allow_nan=False) + "\n", encoding="utf-8", newline="\n"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=Path("/app/data"))
    parser.add_argument("--output", type=Path, default=Path("/app/output/answer.json"))
    args = parser.parse_args()
    solve(args.data, args.output)
