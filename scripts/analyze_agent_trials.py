"""Offline summaries of DC-01 native Harbor results. Input is a jobs directory."""

import argparse
import json
import math
import re
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from statistics import mean, median

CASES = ("S-17", "S-42", "S-68")
CHECKS = {
    "citations": (
        "known_evidence",
        "asset_scope",
        "shift_scope",
        "available_by_cutoff",
        "asset_evidence",
        "alarm_trigger",
        "flow_evidence",
        "lab_support",
        "historical_exclusions",
        "instrument_support",
    ),
    "temporal": ("available_by_cutoff", "flow_evidence", "lab_support", "historical_exclusions"),
    "balance": ("observed_gap", "physical_class"),
    "meter": ("meter_attribution", "instrument_support"),
}


def load(path):
    try:
        data = json.loads(path.read_bytes())
        return data if isinstance(data, dict) else {}
    except (FileNotFoundError, UnicodeError, ValueError):
        return {}


def label(value):
    return (
        value
        if isinstance(value, str)
        and re.fullmatch(r"[A-Za-z0-9._:/-]{1,160}", value)
        and "://" not in value
        else "unknown"
    )


def wilson(k, n):
    if not n:
        return None
    z = 1.959963984540054
    p = k / n
    center = p + z * z / (2 * n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return [max(0, (center - half) / (1 + z * z / n)), min(1, (center + half) / (1 + z * z / n))]


def outcome(result):
    error = (result.get("exception_info") or {}).get("exception_type")
    if error:
        if error == "AgentTimeoutError":
            return "agent_timeout"
        if error in {"AgentSetupTimeoutError", "EnvironmentStartTimeoutError"} or (
            result.get("environment_setup")
            and not result.get("agent_execution")
            and not result.get("verifier")
        ):
            return "setup_failure"
        if error in {
            "VerifierTimeoutError",
            "AuthenticationError",
            "RateLimitError",
            "ServiceUnavailableError",
            "APIConnectionError",
            "ArtifactTransferError",
            "VerifierError",
        }:
            return "infrastructure_failure"
        return "exception_needs_review"
    reward = ((result.get("verifier_result") or {}).get("rewards") or {}).get("reward")
    if result.get("finished_at") and type(reward) in (float, int) and reward in (0, 1):
        return "pass" if reward else "scored_failure"
    return "incomplete_or_unscored"


def duration(result):
    try:
        seconds = (
            datetime.fromisoformat(result["finished_at"])
            - datetime.fromisoformat(result["started_at"])
        ).total_seconds()
        return seconds if seconds >= 0 else None
    except (ValueError, TypeError, KeyError):
        return None


def ratio(k, n):
    return {"correct": k, "eligible": n, "rate": k / n if n else None}


def summarize(records):
    counts = Counter(outcome(r) for r, _ in records)
    scored = counts["pass"] + counts["scored_failure"]
    metrics = defaultdict(list)
    durations = []
    usage = defaultdict(list)
    for result, diag in records:
        for field in ("n_input_tokens", "n_cache_tokens", "n_output_tokens", "cost_usd"):
            value = (result.get("agent_result") or {}).get(field)
            if type(value) in (float, int) and math.isfinite(value) and value >= 0:
                usage[field].append(value)
        if outcome(result) not in {"pass", "scored_failure"}:
            continue
        seconds = duration(result)
        if seconds is not None:
            durations.append(seconds)
        if diag.get("status") not in {"graded", "missing_answer", "invalid_submission"}:
            continue
        metrics["invalid_output"].append(
            diag["status"] != "graded" or diag.get("checks", {}).get("case_completeness") is False
        )
        for case in CASES:
            row = (diag.get("cases") or {}).get(case, {})
            metrics[case].append(row.get("passed") is True)
            checks = row.get("checks", {})
            for name, fields in CHECKS.items():
                metrics[name].append(all(checks.get(field) is True for field in fields))
            if case == "S-68":
                metrics["insufficient_evidence"].append(
                    all(
                        checks.get(field) is True
                        for field in ("sample_decision", "lab_support", "historical_exclusions")
                    )
                )
    return {
        "attempts": len(records),
        "scored": scored,
        "passes": counts["pass"],
        "scored_failures": counts["scored_failure"],
        "outcomes": dict(counts),
        "pass_rate": counts["pass"] / scored if scored else None,
        "wilson95": wilson(counts["pass"], scored),
        "infrastructure_rate": (counts["setup_failure"] + counts["infrastructure_failure"])
        / len(records),
        "diagnostics": {
            k: ratio(sum(metrics[k]), len(metrics[k]))
            for k in (*CASES, *CHECKS, "insufficient_evidence", "invalid_output")
        },
        "duration_seconds": {
            "reported": len(durations),
            "mean": mean(durations) if durations else None,
            "median": median(durations) if durations else None,
        },
        "usage": {
            k: {"reported": len(usage[k]), "sum": sum(usage[k]) if usage[k] else None}
            for k in ("n_input_tokens", "n_cache_tokens", "n_output_tokens", "cost_usd")
        },
    }


def analyze(root):
    groups = defaultdict(list)
    for job in sorted(root.iterdir()):
        if not job.is_dir():
            continue
        for trial in sorted(job.iterdir()):
            if not trial.is_dir() or not any(
                (trial / name).is_file()
                for name in ("result.json", "trial.log", "config.json", "lock.json")
            ):
                continue
            result = load(trial / "result.json")
            if result.get("task_name") not in (None, "ethanol-purity-alarm"):
                continue
            info = result.get("agent_info") or {}
            model = info.get("model_info") or {}
            key = tuple(
                label(val)
                for val in (
                    info.get("name"),
                    info.get("version"),
                    model.get("provider"),
                    model.get("name"),
                    result.get("task_checksum"),
                )
            )
            groups[key].append((result, load(trial / "verifier/diagnostics.json")))
    return [
        dict(agent=k[0], version=k[1], provider=k[2], model=k[3], checksum=k[4], **summarize(v))
        for k, v in sorted(groups.items())
    ]


def markdown(rows):
    lines = [
        "| Agent | Model | Attempts | Scored | Passes | Failures | Setup failures | Pass rate (95% Wilson) | Mean seconds | Reported USD (coverage) |",
        "|---|---|---:|---:|---:|---:|---:|---|---:|---|",
    ]
    for r in rows:
        ci = r["wilson95"]
        rate = f"{r['pass_rate']:.1%} ({ci[0]:.1%}–{ci[1]:.1%})" if ci else "—"
        cost = r["usage"]["cost_usd"]
        dollars = "n/a" if cost["sum"] is None else f"{cost['sum']:.4f}"
        average = r["duration_seconds"]["mean"]
        seconds = "n/a" if average is None else f"{average:.3f}"
        lines.append(
            f"| {r['agent']} | {r['model']} | {r['attempts']} | {r['scored']} | {r['passes']} "
            f"| {r['scored_failures']} | {r['outcomes'].get('setup_failure', 0)} | {rate} "
            f"| {seconds} | {dollars} ({cost['reported']}/{r['attempts']}) |"
        )
    return "\n".join(lines)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("jobs", type=Path)
    parser.add_argument("--format", choices=("json", "markdown"), default="json")
    args = parser.parse_args()
    rows = analyze(args.jobs)
    print(markdown(rows) if args.format == "markdown" else json.dumps(rows, indent=2))
