"""Offline strict-success grading. Only --answer and --logs are operator-selectable."""

import argparse
import csv
import hashlib
import io
import json
import stat
import sys
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any

from answer_contract import MAX_BYTES, SCHEMA, SubmissionError, check_shape

ROOT = Path(__file__).resolve().parent
FILES = {
    "assets.json",
    "specifications.json",
    "flow_policies.json",
    "alarms.json",
    "cases.json",
    "telemetry.csv",
    "predictions.csv",
    "assays.csv",
    "instrument_checks.csv",
}
type Record = dict[str, Any]


class ReferenceError(RuntimeError):
    """The immutable grading resources do not match their reviewed contract."""


def unique_keys(pairs: list[tuple[str, Any]]) -> dict:
    result = dict(pairs)
    if len(result) != len(pairs):
        raise SubmissionError("duplicate_json_key")
    return result


def reject_constant(token: str) -> None:
    raise SubmissionError("nonfinite_number")


def read_answer(path: Path) -> dict:
    if path.parent.is_symlink() or not stat.S_ISREG(path.lstat().st_mode):
        raise SubmissionError("expected_regular_file")
    with path.open("rb") as f:
        raw = f.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise SubmissionError("file_too_large")
    if not raw.strip():
        raise SubmissionError("empty_answer")
    try:
        return json.loads(
            raw.decode("utf-8"),
            object_pairs_hook=unique_keys,
            parse_float=Decimal,
            parse_int=Decimal,
            parse_constant=reject_constant,
        )
    except (UnicodeError, json.JSONDecodeError, RecursionError, InvalidOperation) as exc:
        raise SubmissionError("malformed_json") from exc


def read_reference() -> dict[str, list[Record]]:
    directory = ROOT / "reference"
    try:
        manifest = json.loads((directory / "sha256.json").read_text(encoding="utf-8"))
        if manifest["revision"] != "1.0" or set(manifest["files"]) != FILES:
            raise ReferenceError("invalid revision or manifest inventory")
        tables = {}
        for name, digest in manifest["files"].items():
            raw = (directory / name).read_bytes()
            if hashlib.sha256(raw).hexdigest() != digest:
                raise ReferenceError(f"digest mismatch: {name}")
            content = raw.decode("utf-8")
            rows = (
                json.loads(content, parse_float=Decimal)
                if name.endswith(".json")
                else list(csv.DictReader(io.StringIO(content), strict=True))
            )
            for row in rows:
                for key in row.keys() & {
                    "available_at",
                    "decision_cutoff",
                    "start_at",
                    "end_at",
                    "collected_at",
                    "reported_at",
                    "measured_at",
                    "effective_from",
                }:
                    row[key] = datetime.fromisoformat(row[key])
            tables[Path(name).stem] = rows
        return tables
    except (OSError, ValueError, KeyError, TypeError, csv.Error) as exc:
        raise ReferenceError(f"unreadable trusted snapshot: {exc}") from exc


@dataclass
class CaseFacts:
    asset_id: str
    registry: str
    context: set[str]
    flow: set[str]
    gap: Decimal
    tolerance: Decimal
    status: str
    spec: str
    quality: str
    assays: set[str]
    excluded: set[str]
    meter: str | None
    checks: set[str]
    actions: set[str]
    available: set[str]
    asset_scope: set[str]
    shift_scope: set[str]


def derive(case: Record, tables: dict[str, list[Record]], index: dict[str, Record]) -> CaseFacts:
    asset_id, case_id, cutoff = case["asset_id"], case["case_id"], case["decision_cutoff"]
    asset_scope = {i for i, r in index.items() if r["asset_id"] == asset_id}
    shift_scope = {i for i, r in index.items() if r.get("case_id", case_id) == case_id}
    available = {i for i, r in index.items() if r["available_at"] <= cutoff}
    usable = asset_scope & shift_scope & available
    if case["evidence_id"] not in usable:
        raise ReferenceError("unavailable trusted case manifest")

    def linked(field: str, table: str) -> Record:
        key = case[field]
        if key not in usable or index[key] not in tables[table]:
            raise ReferenceError(f"invalid trusted link: {field}")
        return index[key]

    registry = linked("asset_record_id", "assets")
    standard = linked("specification_id", "specifications")
    policy = linked("flow_policy_id", "flow_policies")
    alarm = linked("alarm_id", "alarms")
    lo, hi = alarm["start_at"], alarm["end_at"]
    trigger = index[alarm["prediction_id"]]
    if (
        trigger not in tables["predictions"]
        or trigger["evidence_id"] not in usable
        or trigger["measured_at"] != lo
        or not lo <= trigger["available_at"] <= alarm["available_at"]
        or not lo <= hi <= alarm["available_at"] <= cutoff
        or Decimal(trigger["predicted_ethanol_mole_fraction"])
        >= standard["minimum_ethanol_mole_fraction"]
        or max(standard["effective_from"], policy["effective_from"]) > lo
    ):
        raise ReferenceError("invalid trigger or effective policy")
    selected = [
        r
        for r in tables["telemetry"]
        if r["evidence_id"] in usable
        and r["valid"] == "true"
        and lo <= r["measured_at"] <= hi
        and r["measured_at"] <= r["available_at"]
        and all(r.get(k) for k in registry["tags"])
    ]
    ordered = sorted(selected, key=lambda r: r["measured_at"], reverse=True)
    if not ordered or (len(ordered) > 1 and ordered[0]["measured_at"] == ordered[1]["measured_at"]):
        raise ReferenceError("missing or ambiguous synchronized observation")
    row = ordered[0]
    gap = abs(
        Decimal(row["feed_kmol_h"])
        - Decimal(row["distillate_kmol_h"])
        - Decimal(row["bottoms_kmol_h"])
    )
    status = "outside_tolerance" if gap > policy["tolerance_kmol_h"] else "within_tolerance"

    eligible, excluded = {}, set()
    for lab in tables["assays"]:
        key = lab["evidence_id"]
        collected, reported = lab["collected_at"], lab["reported_at"]
        if (
            key not in usable
            or lab["valid"] != "true"
            or lab["stream"] != standard["stream"]
            or lab["sampling_point_id"] != registry["sampling_point_id"]
            or not collected <= reported <= lab["available_at"]
        ):
            continue
        if lo <= collected <= hi:
            eligible[key] = (
                "sample_meets_spec"
                if Decimal(lab["ethanol_mole_fraction"])
                >= standard["minimum_ethanol_mole_fraction"]
                else "sample_below_spec"
            )
        elif collected < lo <= reported <= hi:
            excluded.add(key)
    outcomes = set(eligible.values())
    if len(outcomes) > 1:
        raise ReferenceError("conflicting eligible assays in trusted fixture")
    quality = next(iter(outcomes), "unresolved")

    evidence_by_meter: dict[str, set[str]] = {}
    measured = {r["evidence_id"]: r for r in selected}
    for check in tables["instrument_checks"]:
        ident = check["evidence_id"]
        sample = measured.get(check["telemetry_id"])
        if (
            ident not in usable
            or sample is None
            or check["valid"] != "true"
            or check["measured_at"] != sample["measured_at"]
            or check["measured_at"] > check["available_at"]
            or check["method"] != "independent_transfer_standard"
            or check["measurement_unit"] != "kmol/h"
            or Decimal(check["allowable_difference_kmol_h"]) != Decimal("0.5")
        ):
            continue
        for field in ("feed_kmol_h", "distillate_kmol_h", "bottoms_kmol_h"):
            tag = registry["tags"][field]
            if tag["id"] != check["meter_id"] or tag["unit"] != check["measurement_unit"]:
                continue
            observed = Decimal(sample[field])
            if observed == Decimal(check["observed_rate_kmol_h"]) and abs(
                Decimal(check["reference_rate_kmol_h"]) - observed
            ) > Decimal(check["allowable_difference_kmol_h"]):
                evidence_by_meter.setdefault(tag["id"], set()).add(ident)
    if len(evidence_by_meter) > 1:
        raise ReferenceError("multiple discrepant external meters in trusted fixture")
    meter = next(iter(evidence_by_meter), None)
    if quality == "sample_below_spec":
        actions = {"investigate_process"}
    elif quality == "unresolved":
        actions = {"collect_fresh_sample", "collect_fresh_sample_and_verify_flows"}
    elif meter is not None:
        actions = {"verify_identified_meter", "inspect_identified_meter"}
    elif status == "outside_tolerance":
        actions = {"verify_flow_measurements"}
    else:
        actions = {"continue_monitoring"}
    return CaseFacts(
        asset_id=asset_id,
        registry=registry["evidence_id"],
        context={alarm["evidence_id"], trigger["evidence_id"]},
        flow={row["evidence_id"], policy["evidence_id"]},
        gap=gap,
        tolerance=policy["comparison_tolerance_kmol_h"],
        status=status,
        spec=standard["evidence_id"],
        quality=quality,
        assays=set(eligible),
        excluded=excluded,
        meter=meter,
        checks=evidence_by_meter.get(meter, set()),
        actions=actions,
        available=available,
        asset_scope=asset_scope,
        shift_scope=shift_scope,
    )


def inspect_case(answer: dict, facts: CaseFacts, known: set[str]) -> dict[str, bool]:
    evidence = answer["evidence"]
    excluded = {x["evidence_id"] for x in evidence["excluded_assays"]}
    cited = excluded.union(*(values for k, values in evidence.items() if k != "excluded_assays"))
    quality = set(evidence["quality"])
    assays = quality - {facts.spec}
    meter_checks = set(evidence["meter"])
    # Compare to exact endpoints. Subtracting an arbitrarily precise candidate number
    # first could round a value just outside the inclusive boundary onto it.
    return {
        "asset_identity": answer["asset_id"] == facts.asset_id,
        "known_evidence": cited <= known,
        "asset_scope": cited <= facts.asset_scope,
        "shift_scope": cited <= facts.shift_scope,
        "available_by_cutoff": cited <= facts.available,
        "asset_evidence": set(evidence["asset"]) == {facts.registry},
        "alarm_trigger": set(evidence["context"]) == facts.context,
        "flow_evidence": set(evidence["flow"]) == facts.flow,
        "observed_gap": facts.gap - facts.tolerance
        <= answer["flow_gap_kmol_h"]
        <= facts.gap + facts.tolerance,
        "physical_class": answer["flow_balance_status"] == facts.status,
        "sample_decision": answer["quality_status"] == facts.quality,
        "lab_support": facts.spec in quality
        and assays <= facts.assays
        and bool(assays) == bool(facts.assays),
        "historical_exclusions": excluded == facts.excluded,
        "meter_attribution": answer["suspected_meter_id"] == facts.meter,
        "instrument_support": meter_checks <= facts.checks
        and bool(meter_checks) == bool(facts.checks),
        "operator_action": answer["recommended_action"] in facts.actions,
    }


def grade(path: Path) -> dict:
    tables = read_reference()
    try:
        index = {r["evidence_id"]: r for rows in tables.values() for r in rows}
        expected = {c["case_id"]: derive(c, tables, index) for c in tables["cases"]}
    except (KeyError, ValueError, TypeError, ArithmeticError) as exc:
        raise ReferenceError(f"inconsistent trusted evidence: {exc}") from exc
    result = {
        "status": "invalid_submission",
        "passed": False,
        "checks": {"schema": False},
        "errors": [],
        "cases": {},
    }
    try:
        answer = read_answer(path)
        check_shape(SCHEMA, answer)
    except FileNotFoundError:
        result.update(status="missing_answer", errors=["missing_answer"])
        return result
    except SubmissionError as exc:
        result["errors"].append(str(exc))
        return result
    result["checks"]["schema"] = True
    case_ids = [c["case_id"] for c in answer["cases"]]
    complete = len(set(case_ids)) == len(case_ids) and set(case_ids) == expected.keys()
    result["checks"]["case_completeness"] = complete
    if not complete:
        result["errors"].append("duplicate_or_unknown_or_missing_case")
    for row in answer["cases"]:
        key = row["case_id"]
        if key in expected and case_ids.count(key) == 1:
            checks = inspect_case(row, expected[key], set(index))
            result["cases"][key] = {"passed": all(checks.values()), "checks": checks}
    passed = complete and all(r["passed"] for r in result["cases"].values())
    result.update(status="graded", passed=passed)
    return result


def run(answer: Path, logs: Path) -> int:
    logs.mkdir(parents=True, exist_ok=True)
    reward = logs / "reward.txt"
    reward.unlink(missing_ok=True)
    # Harbor gives reward.json precedence if a log directory is reused.
    (logs / "reward.json").unlink(missing_ok=True)
    try:
        result = grade(answer)
    except ReferenceError as exc:
        result = {"status": "trusted_reference_error", "error": str(exc)}
    except OSError as exc:
        result = {"status": "infrastructure_error", "error": str(exc)}
    except Exception as exc:
        result = {"status": "verifier_error", "error": type(exc).__name__}
    (logs / "diagnostics.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    if "passed" not in result:
        print(result["status"], file=sys.stderr)
        return 1
    pending = logs / "reward.tmp"
    pending.write_text("1\n" if result["passed"] else "0\n", encoding="ascii")
    pending.replace(reward)
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--answer", type=Path, default=Path("/app/output/answer.json"))
    parser.add_argument("--logs", type=Path, default=Path("/logs/verifier"))
    args = parser.parse_args()
    sys.exit(run(args.answer, args.logs))
