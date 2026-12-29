"""Reconstruct a candidate package in an isolated Git repository and smoke-test both images."""

import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
import tomllib
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TASK = Path("tasks/condition-monitoring/ethanol-purity-alarm")
ROLES = ("environment", "tests")


def run(*args, cwd=ROOT, capture=False, expected=0):
    result = subprocess.run([str(arg) for arg in args], cwd=cwd, capture_output=capture)
    if result.returncode != expected:
        raise RuntimeError(f"{args} exited {result.returncode}: {result.stderr or ''}")
    return result.stdout if capture else None


def reconstruct(work):
    repo, clean = work / "index-source", work / "checkout"
    repo.mkdir()
    clean.mkdir()
    tracked = run(
        "git",
        "ls-files",
        "-z",
        "--",
        TASK,
        "scripts",
        ".gitattributes",
        "docs/validation-plan.md",
        capture=True,
    )
    paths = {Path(p.decode()) for p in tracked.split(b"\0") if p}
    pins = json.loads((ROOT / TASK / "tests/reference/sha256.json").read_bytes())["files"]
    paths.update(TASK / "environment/data" / name for name in pins)
    for role in ROLES:
        paths.update(TASK / role / name for name in ("Dockerfile", ".dockerignore"))
    for path in paths:
        (repo / path).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / path, repo / path)
    run("git", "init", "-q", cwd=repo)
    run("git", "-c", "core.autocrlf=true", "add", "--", ".", cwd=repo)
    scripts = [TASK / "solution/solve.sh", TASK / "tests/test.sh"]
    run("git", "update-index", "--chmod=+x", "--", *scripts, cwd=repo)
    for path in scripts:
        assert run("git", "ls-files", "--stage", "--", path, cwd=repo, capture=True).startswith(
            b"100755 "
        )
    run(
        "git",
        "-c",
        "core.autocrlf=true",
        "checkout-index",
        "--all",
        "--prefix=" + clean.as_posix() + "/",
        cwd=repo,
    )
    task = clean / TASK
    for path in scripts:
        assert b"\r" not in (clean / path).read_bytes()
    for role in ROLES:
        assert b"\r" not in (task / role / "Dockerfile").read_bytes()
    approved = dict(
        re.findall(
            r"\| ([\w.]+) \| .([0-9a-f]{64}). \|",
            (clean / "docs/validation-plan.md").read_text(encoding="utf-8"),
        )
    )
    assert len(approved) == 9 and approved == pins
    for name, digest in approved.items():
        for directory in ("environment/data", "tests/reference"):
            assert hashlib.sha256((task / directory / name).read_bytes()).hexdigest() == digest
    run(sys.executable, "-m", "scripts.validate_fixtures", cwd=clean)
    return task, approved


def mount(source, destination, readonly=False):
    return [
        "--mount",
        f"type=bind,src={source},dst={destination}" + (",readonly" if readonly else ""),
    ]


def smoke(work, task, approved):
    tags = []
    suffix = uuid.uuid4().hex
    try:
        for role in ROLES:
            tag = f"assetops-ethanol-{role}:phase5-{suffix}"
            run("docker", "build", "--check", task / role)
            run("docker", "build", "--tag", tag, task / role)
            tags.append(tag)
        agent, verifier = tags
        docker = ["docker", "run", "--rm", "--network", "none"]
        config = tomllib.loads((task / "task.toml").read_text(encoding="utf-8"))
        assert (
            run(*docker, agent, "id", "-un", capture=True).decode().strip()
            == config["agent"]["user"]
        )
        inspection = """
import hashlib,json,os,sys
from pathlib import Path
app=Path('/app')
assert os.getuid()==10001 and not os.access(app,os.W_OK)
assert {p.name for p in app.iterdir()}=={'data','answer.schema.json','output'}
assert list((app/'output').iterdir())==[]
assert not any(Path(p).exists() for p in ['/tests','/solution','/logs/verifier/reward.txt'])
private = {'answer_contract.py','test_counterfactuals.py','test_verifier_controls.py',
           'solve.py','verifier.py','sha256.json','reward.txt','answer.json'}
for root, dirs, files in os.walk('/'):
    if root == '/':
        dirs[:] = [name for name in dirs if name not in {'proc','sys','dev'}]
    assert private.isdisjoint(files), root
assert not os.access(app/'data',os.W_OK) and not os.access(app/'answer.schema.json',os.W_OK)
for p in (app/'data').iterdir(): assert not os.access(p,os.W_OK)
(app/'output/answer.json').write_text('{}')
schema=json.loads((app/'answer.schema.json').read_bytes())
assert schema['properties']['schema_version']['const']=='1.0'
print(json.dumps({p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (app/'data').iterdir()}))
"""
        assert json.loads(run(*docker, agent, "python", "-c", inspection, capture=True)) == approved
        run(*docker, agent, "python", "--version")
        run(*docker, verifier, "bash", "-n", "/tests/test.sh")
        run(
            *docker,
            verifier,
            "sh",
            "-ec",
            "test ! -e /solution && test ! -e /app/data && test -x /tests/test.sh",
        )
        print(
            "A-D, J passed: clean builds, evidence digests, schema, initial inventory, write permissions.",
            flush=True,
        )
        output, logs = work / "output", work / "logs"
        output.mkdir()
        logs.mkdir()
        answer = output / "answer.json"
        payload = run(
            *docker,
            *mount(task / "solution", "/solution", True),
            agent,
            "bash",
            "-ec",
            "bash /solution/solve.sh && cat /app/output/answer.json",
            capture=True,
        )
        answer.write_bytes(payload)
        local = work / "local.json"
        run(
            sys.executable,
            task / "solution/solve.py",
            "--data",
            task / "environment/data",
            "--output",
            local,
        )
        assert answer.read_bytes() == local.read_bytes()
        assert (
            hashlib.sha256(answer.read_bytes()).hexdigest()
            == "536c2e93a3803b89a3e13c107cf896136803549538d53d387ad0ab230efd6c0e"
        )
        print("E passed: container and local oracle match reviewed answer digest.", flush=True)
        grade = [*docker, *mount(output, "/app/output", True), *mount(logs, "/logs/verifier")]

        def check(reward, case=None, predicate=None):
            run(*grade, verifier, "/tests/test.sh")
            assert (logs / "reward.txt").read_text().strip() == reward
            diag = json.loads((logs / "diagnostics.json").read_bytes())
            if case:
                assert diag["cases"][case]["checks"][predicate] is False
            return diag

        check("1")
        answer.unlink()
        assert check("0")["status"] == "missing_answer"
        for case, field, value, predicate in [
            ("S-68", "suspected_meter_id", "FT-103", "meter_attribution"),
            ("S-68", "quality_status", "sample_meets_spec", "lab_support"),
            ("S-17", "flow_gap_kmol_h", 0.2, "observed_gap"),
        ]:
            obj = json.loads(local.read_bytes())
            row = next(r for r in obj["cases"] if r["case_id"] == case)
            row[field] = value
            if predicate == "lab_support":
                row["evidence"]["quality"].append(
                    row["evidence"]["excluded_assays"][0]["evidence_id"]
                )
            answer.write_text(json.dumps(obj))
            check("0", case, predicate)
        print("F-H passed: rewards 1, 0, 0, 0, 0.", flush=True)
        ref = work / "fault-injection"
        shutil.copytree(task / "tests/reference", ref)
        lab = ref / "assays.csv"
        lab.write_bytes(lab.read_bytes() + b"\n")
        for fault in ("corrupt", "absent"):
            if fault == "absent":
                lab.unlink()
            (logs / "reward.txt").write_text("1")
            (logs / "reward.json").write_text('{"reward":1}')
            run(
                *grade,
                *mount(ref, "/tests/reference", True),
                verifier,
                "/tests/test.sh",
                expected=1,
            )
            assert (
                json.loads((logs / "diagnostics.json").read_bytes())["status"]
                == "trusted_reference_error"
            )
            assert not any((logs / name).exists() for name in ("reward.txt", "reward.json"))
        print("I passed: two trusted failures unscored, stale rewards cleared.", flush=True)
    finally:
        for tag in tags:
            run("docker", "image", "rm", tag)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="assetops-ethanol-phase5-") as directory:
        work = Path(directory).resolve()
        task, approved = reconstruct(work)
        smoke(work, task, approved)
