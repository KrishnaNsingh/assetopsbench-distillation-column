"""Validate the published evidence from disk. Run as python -m scripts.validate_fixtures."""

import argparse
import csv
import json
import re
from datetime import datetime, timedelta
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any

from .fixture_schema import CHANNELS, DATA, TABLES

type Row = dict[str, Any]
type Tables = dict[str, list[Row]]


class FixtureError(ValueError):
    """An input record violates the dataset contract."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise FixtureError(message)


def unique_object(pairs: list[tuple[str, Any]]) -> Row:
    record = dict(pairs)
    require(len(record) == len(pairs), "duplicate JSON key")
    return record


def parse_value(kind: str, value: Any, csv_field: bool) -> Any:
    if kind == "bool":
        if csv_field:
            require(value in ("true", "false"), "expected lowercase Boolean")
            return value == "true"
        require(type(value) is bool, "expected JSON Boolean")
    elif kind in ("decimal", "fraction"):
        if csv_field:
            require(
                isinstance(value, str) and bool(re.fullmatch(r"-?[0-9]+(?:\.[0-9]+)?", value)),
                "expected finite decimal text",
            )
        else:
            require(type(value) in (Decimal, int), "expected JSON number")
        number = Decimal(value)
        require(number.is_finite(), "nonfinite value")
        require(number.as_tuple().exponent >= -6, "more than six decimal places")
        if kind == "fraction":
            require(0 <= number <= 1, "mole fraction outside [0,1]")
        return number
    elif kind == "tags":
        expected = {
            field: {"id": tag, "unit": unit} for field, (tag, unit, _, _) in CHANNELS.items()
        }
        require(value == expected, "invalid channel tag dictionary or unit")
    else:
        require(isinstance(value, str) and bool(value.strip()), "expected nonempty text")
        if kind == "id":
            require(bool(re.fullmatch(r"E-[0-9a-f]{10}", value)), "invalid evidence ID")
        if kind == "time":
            require(
                bool(
                    re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z", value)
                ),
                "expected UTC seconds with Z",
            )
            return datetime.fromisoformat(value)
    return value


def read_table(path: Path) -> list[Row]:
    fields = TABLES[path.name]
    csv_field = path.suffix == ".csv"
    with path.open(encoding="utf-8", newline="") as file:
        if csv_field:
            reader = csv.DictReader(file, strict=True)
            require(reader.fieldnames == list(fields), f"{path.name}: invalid columns")
            raw = list(reader)
        else:
            raw = json.load(file, object_pairs_hook=unique_object, parse_float=Decimal)
    require(isinstance(raw, list) and bool(raw), f"{path.name}: expected records")
    result = []
    for index, row in enumerate(raw, 1):
        require(
            isinstance(row, dict) and row.keys() == fields.keys(),
            f"{path.name} row {index}: fields",
        )
        parsed = {}
        for name, kind in fields.items():
            try:
                parsed[name] = parse_value(kind, row[name], csv_field)
            except (ValueError, InvalidOperation) as exc:
                raise FixtureError(f"{path.name} row {index}, {name}: {exc}") from exc
        require(
            parsed["synthetic"] and parsed["asset_id"] == "DC-01",
            f"{path.name}: provenance or asset",
        )
        result.append(parsed)
    return result


def flow_gap(feed: Decimal, distillate: Decimal, bottoms: Decimal) -> Decimal:
    require(all(x.is_finite() and x >= 0 for x in (feed, distillate, bottoms)), "invalid flow")
    return abs(feed - distillate - bottoms)


def within_tolerance(gap: Decimal, tolerance: Decimal) -> bool:
    return gap <= tolerance


def in_window(row: Row, event: str, alarm: Row, cutoff: datetime) -> bool:
    return (
        row["case_id"] == alarm["case_id"]
        and row["asset_id"] == alarm["asset_id"]
        and alarm["start_at"] <= row[event] <= alarm["end_at"]
        and row[event] <= row["available_at"] <= cutoff
    )


def eligible_assay(row: Row, alarm: Row, cutoff: datetime, sampling_point: str) -> bool:
    return (
        row["valid"]
        and row["sampling_point_id"] == sampling_point
        and row["stream"] == "distillate"
        and row["collected_at"] <= row["reported_at"] <= row["available_at"]
        and in_window(row, "collected_at", alarm, cutoff)
    )


def latest_snapshot(rows: list[Row], alarm: Row, cutoff: datetime) -> Row:
    candidates = [r for r in rows if r["valid"] and in_window(r, "measured_at", alarm, cutoff)]
    require(bool(candidates), "no eligible telemetry")
    latest = max(r["measured_at"] for r in candidates)
    selected = [r for r in candidates if r["measured_at"] == latest]
    require(len(selected) == 1, "ambiguous latest telemetry")
    return selected[0]


def checked_channel(check: Row, snapshot: Row) -> str:
    for field, (tag, unit, low, high) in CHANNELS.items():
        if tag == check["meter_id"] and unit == "kmol/h":
            require(
                check["telemetry_id"] == snapshot["evidence_id"]
                and all(check[k] == snapshot[k] for k in ("case_id", "asset_id", "measured_at"))
                and snapshot["valid"]
                and check["observed_rate_kmol_h"] == snapshot[field],
                "meter association or observed reading differs from synchronized snapshot",
            )
            require(low <= check["reference_rate_kmol_h"] <= high, "reference outside flow range")
            return field
    raise FixtureError("unknown flow meter")


def supported_discrepancy(check: Row, alarm: Row, cutoff: datetime) -> bool:
    """Evaluate a linked comparison on its declared measurement basis."""
    return (
        check["valid"]
        and check["measurement_unit"] == "kmol/h"
        and check["method"] == "independent_transfer_standard"
        and check["allowable_difference_kmol_h"] > 0
        and in_window(check, "measured_at", alarm, cutoff)
        and abs(check["observed_rate_kmol_h"] - check["reference_rate_kmol_h"])
        > check["allowable_difference_kmol_h"]
    )


def check_shift(case: Row, group: Tables, shared: dict[str, Row]) -> None:
    cutoff = case["decision_cutoff"]
    start = group["alarms.json"][0]["start_at"]
    end = start + timedelta(minutes=30)
    alarms = group["alarms.json"]
    alarm = alarms[0]
    require(len(alarms) == 1 and case["alarm_id"] == alarm["evidence_id"], "alarm reference")
    require(
        alarm["alarm_type"] == "low_predicted_purity"
        and alarm["end_at"] == end
        and cutoff == end + timedelta(minutes=15)
        and end <= alarm["available_at"] <= cutoff,
        "alarm timing or type",
    )
    for filename, reference in (
        ("assets.json", "asset_record_id"),
        ("specifications.json", "specification_id"),
        ("flow_policies.json", "flow_policy_id"),
    ):
        r = shared[filename]
        require(
            case[reference] == r["evidence_id"]
            and r["available_at"] <= start
            and r.get("effective_from", start) <= start,
            "shared record reference or effective date",
        )
    for rows in group.values():
        for row in rows:
            require(row["available_at"] <= cutoff, "post-cutoff record in snapshot")
            if "measured_at" in row:
                require(row["measured_at"] <= row["available_at"], "measurement chronology")
    telemetry = group["telemetry.csv"]
    latest = latest_snapshot(telemetry, alarm, cutoff)
    times = sorted(r["measured_at"] for r in telemetry)
    require(
        15 <= len(times) <= 25
        and times[0] == start - timedelta(minutes=30)
        and times[-1] == cutoff
        and all(b - a == timedelta(minutes=5) for a, b in zip(times, times[1:])),
        "telemetry cadence or coverage",
    )
    for r in telemetry:
        for name, (_, _, low, high) in CHANNELS.items():
            require(
                Decimal(str(low)) <= r[name] <= Decimal(str(high)), f"{name} outside fixture range"
            )
        require(
            r["vapor_kmol_h"] == r["reflux_kmol_h"] + r["distillate_kmol_h"],
            "total condenser balance",
        )
    spec = shared["specifications.json"]["minimum_ethanol_mole_fraction"]
    predictions = group["predictions.csv"]
    trigger = [p for p in predictions if p["evidence_id"] == alarm["prediction_id"]]
    require(
        len(trigger) == 1
        and trigger[0]["measured_at"] == start
        and trigger[0]["available_at"] <= alarm["available_at"]
        and trigger[0]["predicted_ethanol_mole_fraction"] < spec,
        "missing low trigger prediction",
    )
    for prediction in predictions:
        during_alarm = start <= prediction["measured_at"] <= end
        require(
            (prediction["predicted_ethanol_mole_fraction"] < spec) == during_alarm,
            "prediction history inconsistent with recorded alarm",
        )
    assays = group["assays.csv"]
    point = shared["assets.json"]["sampling_point_id"]
    for r in assays:
        require(r["collected_at"] <= r["reported_at"] <= r["available_at"], "assay chronology")
        require(
            r["sampling_point_id"] == point and r["stream"] == "distillate", "assay sampling point"
        )
    qualified = [r for r in assays if eligible_assay(r, alarm, cutoff, point)]
    telemetry_index = {r["evidence_id"]: r for r in telemetry}
    discrepancies = []
    for r in group["instrument_checks.csv"]:
        require(
            r["measurement_unit"] == "kmol/h"
            and r["allowable_difference_kmol_h"] == Decimal("0.5")
            and r["method"] == "independent_transfer_standard",
            "instrument unit, method or tolerance",
        )
        require(r["telemetry_id"] in telemetry_index, "instrument telemetry reference")
        snapshot = telemetry_index[r["telemetry_id"]]
        field = checked_channel(r, snapshot)
        if supported_discrepancy(r, alarm, cutoff):
            discrepancies.append((field, r, snapshot))

    # Private development acceptance criteria for this fixture revision.
    flows = ("feed_kmol_h", "distillate_kmol_h", "bottoms_kmol_h")
    tolerance = shared["flow_policies.json"]["tolerance_kmol_h"]
    balanced = within_tolerance(flow_gap(*(latest[k] for k in flows)), tolerance)
    case_id = case["case_id"]
    require(balanced == (case_id == "S-42"), "unintended physical gap class")
    if case_id == "S-68":
        require(
            not qualified
            and any(
                r["valid"] and r["collected_at"] < start <= r["reported_at"] <= end for r in assays
            ),
            "missing historical-only lab evidence",
        )
    else:
        require(
            bool(qualified)
            and all((r["ethanol_mole_fraction"] < spec) == (case_id == "S-42") for r in qualified),
            "unintended eligible assay evidence",
        )
    if case_id == "S-17":
        require(len(discrepancies) == 1, "missing independent meter discrepancy")
        field, check, snapshot = discrepancies[0]
        require(
            field == "bottoms_kmol_h" and snapshot == latest, "incorrect instrument association"
        )
        corrected = flow_gap(snapshot[flows[0]], snapshot[flows[1]], check["reference_rate_kmol_h"])
        require(
            within_tolerance(corrected, tolerance), "independent reference fails reconciliation"
        )
    else:
        require(not discrepancies, "unexpected supported meter discrepancy")


def validate(directory: Path) -> dict[str, int]:
    require(directory.is_dir(), f"missing data directory: {directory}")
    require(
        {p.name for p in directory.iterdir()} == TABLES.keys(),
        "missing or unexpected evidence files",
    )
    data = {name: read_table(directory / name) for name in TABLES}
    ids = [r["evidence_id"] for rows in data.values() for r in rows]
    require(len(ids) == len(set(ids)), "duplicate evidence ID")
    shared = {}
    for name in ("assets.json", "flow_policies.json", "specifications.json"):
        require(len(data[name]) == 1, f"{name}: expected one shared record")
        shared[name] = data[name][0]
    asset = shared["assets.json"]
    require(
        asset["dataset_revision"] == "1.0"
        and asset["sampling_point_id"] == "SP-01"
        and asset["asset_type"] == "continuous ethanol-water distillation column",
        "asset metadata",
    )
    spec = shared["specifications.json"]
    require(
        spec["stream"] == "distillate"
        and spec["purity_unit"] == "mole fraction"
        and spec["minimum_ethanol_mole_fraction"] == Decimal("0.85"),
        "product specification",
    )
    policy = shared["flow_policies.json"]
    require(
        policy["tolerance_kmol_h"] == 2
        and policy["comparison_tolerance_kmol_h"] == Decimal("0.001")
        and policy["flow_unit"] == "kmol/h"
        and policy["selection"] == "latest_valid_synchronized",
        "flow policy",
    )
    cases = data["cases.json"]
    case_ids = {c["case_id"] for c in cases}
    require(len(cases) == 3 and case_ids == {"S-42", "S-17", "S-68"}, "invalid case manifest")
    require(len({c["decision_cutoff"].date() for c in cases}) == len(cases), "overlapping shifts")
    shifted = {name: rows for name, rows in data.items() if name not in shared}
    # Revision 1.0 has fixed register sizes. Comparing shifts only to each
    # other would accept the same missing observation in all three.
    per_shift = {
        "cases.json": 1,
        "alarms.json": 1,
        "telemetry.csv": 16,
        "predictions.csv": 4,
        "assays.csv": 2,
        "instrument_checks.csv": 1,
    }
    for name, rows in shifted.items():
        require({r["case_id"] for r in rows} == case_ids, f"{name}: missing or unknown case")
        counts = [sum(r["case_id"] == cid for r in rows) for cid in case_ids]
        require(all(count == per_shift[name] for count in counts), f"{name}: shift coverage")
    for case in cases:
        group = {
            name: [r for r in rows if r["case_id"] == case["case_id"]]
            for name, rows in shifted.items()
        }
        check_shift(case, group, shared)
    return {name: len(rows) for name, rows in data.items()}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=DATA)
    args = parser.parse_args()
    try:
        counts = validate(args.data)
    except (OSError, ValueError, csv.Error) as exc:
        parser.exit(1, f"Invalid fixture: {exc}\n")
    print(f"Validated {len(counts)} tables, {sum(counts.values())} records across three shifts.")


if __name__ == "__main__":
    main()
