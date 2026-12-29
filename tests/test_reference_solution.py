"""Local CLI integration for the two separately deployable programs."""

import csv
import hashlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
TASK = ROOT / "tasks/condition-monitoring/ethanol-purity-alarm"
DATA = TASK / "environment/data"
SOLVE = TASK / "solution/solve.py"
PRIVATE = TASK / "tests"


def execute(script: Path, *args: object, expected: int = 0) -> None:
    result = subprocess.run(
        [sys.executable, "-B", str(script), *map(str, args)], capture_output=True, text=True
    )
    assert result.returncode == expected, (result.stdout, result.stderr)


def run_grader(script: Path, answer: Path, logs: Path) -> tuple[str, dict]:
    execute(script, "--answer", answer, "--logs", logs)
    return (logs / "reward.txt").read_text().strip(), json.loads(
        (logs / "diagnostics.json").read_text()
    )


def test_three_clean_runs_match_audited_decisions(tmp_path: Path):
    outputs = []
    for i in range(3):
        run = tmp_path / str(i)
        answer = run / "output/answer.json"
        execute(SOLVE, "--data", DATA, "--output", answer)
        outputs.append(answer.read_bytes())
        reward, report = run_grader(PRIVATE / "verifier.py", answer, run / "logs")
        assert reward == "1" and report["passed"]
    assert len(set(outputs)) == 1
    cases = {r["case_id"]: r for r in json.loads(outputs[0])["cases"]}
    for case_id, quality, gap, assay, meter in [
        ("S-42", "sample_below_spec", 1, "E-8da1beeab9", None),
        ("S-17", "sample_meets_spec", 5, "E-5d7a83ec1f", "FT-103"),
        ("S-68", "unresolved", 5, None, None),
    ]:
        row = cases[case_id]
        assert (row["quality_status"], row["flow_gap_kmol_h"], row["suspected_meter_id"]) == (
            quality,
            gap,
            meter,
        )
        if assay:
            assert assay in row["evidence"]["quality"]
    assert cases["S-17"]["evidence"]["meter"] == ["E-507a277690"]
    assert cases["S-68"]["evidence"]["excluded_assays"] == [
        {"evidence_id": "E-ad1bf65cb7", "reason": "collected_before_alarm"}
    ]


def test_release_files_match_public_and_trusted_contracts():
    pins = json.loads((PRIVATE / "reference/sha256.json").read_text())
    documented = dict(
        re.findall(
            r"\| ([\w.]+) \| .([0-9a-f]{64}). \|",
            (ROOT / "docs/validation-plan.md").read_text(encoding="utf-8"),
        )
    )
    assert len(documented) == 9 and pins == {"revision": "1.0", "files": documented}
    assert {p.name for p in (PRIVATE / "reference").iterdir()} == set(documented) | {"sha256.json"}
    assert {
        p.relative_to(TASK / "environment").as_posix()
        for p in (TASK / "environment").rglob("*")
        if p.is_file()
    } == {
        "Dockerfile",
        ".dockerignore",
        "answer.schema.json",
        *("data/" + name for name in documented),
    }
    for name, digest in documented.items():
        public = (DATA / name).read_bytes()
        assert public == (PRIVATE / "reference" / name).read_bytes()
        assert hashlib.sha256(public).hexdigest() == digest
    exported = subprocess.check_output([sys.executable, str(PRIVATE / "answer_contract.py")])
    assert json.loads(exported) == json.loads(
        (TASK / "environment/answer.schema.json").read_bytes()
    )


def temporary_snapshot(work: Path, variant: str) -> tuple[Path, Path]:
    """Repin only a disposable verifier copy, simulating a trusted development release."""
    private = Path(
        shutil.copytree(PRIVATE, work / "tests", ignore=shutil.ignore_patterns("__pycache__"))
    )
    public = work / "data"
    public.mkdir()
    ref = private / "reference"
    manifest = json.loads((ref / "sha256.json").read_text())
    labels = {}
    for path in DATA.iterdir():
        for token in re.findall(r"E-[0-9a-f]{10}|S-(?:17|42|68)|FT-103", path.read_text()):
            if token not in labels:
                labels[token] = f"label-{len(labels) + 1}"
    for name in manifest["files"]:
        text = (DATA / name).read_text()
        if variant == "relabeled":
            for old, new in labels.items():
                text = text.replace(old, new)
        if name.endswith(".csv"):
            rows = list(csv.DictReader(text.splitlines()))
            if name == "telemetry.csv":
                for r in rows:
                    r["feed_kmol_h"] += "0"
            if name == "instrument_checks.csv" and variant == "boundary":
                next(r for r in rows if r["case_id"] == "S-17")["reference_rate_kmol_h"] = "60.5"
            if name == "assays.csv" and variant == "boundary":
                for r in rows:
                    if r["evidence_id"] == "E-8da1beeab9":
                        r["available_at"] = "2026-04-07T10:45:01Z"
                    if r["evidence_id"] == "E-5d7a83ec1f":
                        r.update(
                            collected_at="2026-04-09T10:30:00Z",
                            reported_at="2026-04-09T10:45:00Z",
                            available_at="2026-04-09T10:45:00Z",
                            ethanol_mole_fraction="0.850",
                        )
            if name == "telemetry.csv" and variant == "boundary":
                next(r for r in rows if r["evidence_id"] == "E-034c118b8e")["bottoms_kmol_h"] = (
                    "62.999999"
                )
            if name == "assays.csv" and variant == "conflict":
                next(r for r in rows if r["evidence_id"] == "E-52850db77e").update(
                    collected_at="2026-04-07T10:01:00Z",
                    reported_at="2026-04-07T10:20:00Z",
                    available_at="2026-04-07T10:21:00Z",
                )
            with (public / name).open("w", encoding="utf-8", newline="") as file:
                writer = csv.DictWriter(file, fieldnames=list(rows[0]), lineterminator="\n")
                writer.writeheader()
                writer.writerows(reversed(rows))
        else:
            (public / name).write_text(json.dumps(json.loads(text)[::-1]), encoding="utf-8")
        shutil.copyfile(public / name, ref / name)
        manifest["files"][name] = hashlib.sha256((ref / name).read_bytes()).hexdigest()
    (ref / "sha256.json").write_text(json.dumps(manifest), encoding="utf-8")
    return public, private / "verifier.py"


@pytest.mark.parametrize("variant", ["relabeled", "boundary"])
def test_trusted_development_variants(tmp_path, variant):
    data, verifier = temporary_snapshot(tmp_path, variant)
    answer = tmp_path / "answer.json"
    execute(SOLVE, "--data", data, "--output", answer)
    assert run_grader(verifier, answer, tmp_path / "logs")[0] == "1"
    obj = json.loads(answer.read_bytes())
    if variant == "relabeled":
        assert all(r["case_id"].startswith("label-") for r in obj["cases"])
        assert {r["quality_status"] for r in obj["cases"]} == {
            "unresolved",
            "sample_below_spec",
            "sample_meets_spec",
        }
    else:
        rows = {r["case_id"]: r for r in obj["cases"]}
        assert (
            rows["S-17"]["quality_status"] == "sample_meets_spec"
            and rows["S-17"]["suspected_meter_id"] is None
        )
        assert (
            rows["S-42"]["quality_status"] == "unresolved"
            and rows["S-42"]["flow_balance_status"] == "outside_tolerance"
        )
        rows["S-42"]["flow_gap_kmol_h"] = (
            2  # accepted estimate; exact classification still comes from telemetry
        )
        answer.write_text(json.dumps(obj))
        assert run_grader(verifier, answer, tmp_path / "logs")[0] == "1"
        rows["S-42"]["evidence"]["quality"].append("E-8da1beeab9")
        rows["S-42"]["flow_balance_status"] = "within_tolerance"
        answer.write_text(json.dumps(obj))
        reward, report = run_grader(verifier, answer, tmp_path / "logs")
        checks = report["cases"]["S-42"]["checks"]
        assert (
            reward == "0"
            and not checks["available_by_cutoff"]
            and not checks["physical_class"]
            and not checks["lab_support"]
        )


@pytest.mark.parametrize("problem", ["corrupt", "missing", "conflict"])
def test_trusted_failure_has_no_reward_even_after_previous_run(tmp_path, problem):
    data, verifier = temporary_snapshot(tmp_path, "conflict" if problem == "conflict" else "copy")
    path = verifier.parent / "reference/assays.csv"
    if problem == "corrupt":
        path.write_bytes(path.read_bytes() + b"\n")
    elif problem == "missing":
        path.unlink()
    logs = tmp_path / "logs"
    logs.mkdir()
    (logs / "reward.txt").write_text("1")
    (logs / "reward.json").write_text('{"reward":1}')
    execute(verifier, "--answer", tmp_path / "absent.json", "--logs", logs, expected=1)
    assert not (logs / "reward.txt").exists()
    assert not (logs / "reward.json").exists()
    assert (
        json.loads((logs / "diagnostics.json").read_text())["status"] == "trusted_reference_error"
    )
