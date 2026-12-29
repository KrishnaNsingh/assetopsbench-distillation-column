"""Run or inspect the ten deterministic native controls using the standalone Harbor CLI."""

import argparse
import hashlib
import json
import os
import subprocess
from datetime import datetime
from pathlib import Path

from scripts.smoke_packaging import TASK, reconstruct

ANSWER_SHA = "536c2e93a3803b89a3e13c107cf896136803549538d53d387ad0ab230efd6c0e"


def read(path):
    return json.loads(path.read_bytes())


def seconds(interval):
    start = datetime.fromisoformat(interval["started_at"])
    finish = datetime.fromisoformat(interval["finished_at"])
    return round((finish - start).total_seconds(), 3)


def inspect_trial(job, agent):
    (result_path,) = job.glob("*/result.json")
    trial = result_path.parent
    result = read(result_path)
    job_result = read(job / "result.json")
    stats = job_result["stats"]
    assert result["exception_info"] is None, result["exception_info"]
    assert stats["n_completed_trials"] == 1 and stats["n_retries"] == stats["n_errored_trials"] == 0
    assert result["agent_info"]["name"] == agent
    assert result["task_name"] == "ethanol-purity-alarm"
    assert result["verifier_environment_mode"] == "separate"
    reward = result["verifier_result"]["rewards"]["reward"]
    expected = int(agent == "oracle")
    assert reward == expected == float((trial / "verifier/reward.txt").read_text())
    assert stats["evals"][agent + "__adhoc"]["reward_stats"]["reward"][str(float(expected))] == [
        trial.name
    ]
    manifest = read(trial / "artifacts/manifest.json")
    (entry,) = [row for row in manifest if row["source"] == "/app/output"]
    assert (entry["type"], entry["status"], entry["destination"]) == (
        "directory",
        "ok",
        "artifacts/app/output",
    )
    output = trial / "artifacts/app/output"
    assert output.is_dir() and {p.name for p in output.iterdir()} == (
        {"answer.json"} if expected else set()
    )
    digest = hashlib.sha256((output / "answer.json").read_bytes()).hexdigest() if expected else None
    diag = read(trial / "verifier/diagnostics.json")
    assert diag["status"] == ("graded" if expected else "missing_answer")
    if expected:
        assert digest == ANSWER_SHA
        assert set(diag["cases"]) == {"S-17", "S-42", "S-68"}
        assert all(all(row["checks"].values()) for row in diag["cases"].values())
    return dict(
        job=job.name,
        job_id=job_result["id"],
        trial_id=result["id"],
        trial=trial.name,
        checksum=result["task_checksum"],
        agent=agent,
        reward=reward,
        status=diag["status"],
        digest=digest,
        start=result["started_at"],
        end=result["finished_at"],
        total=seconds(result),
        setup=seconds(result["environment_setup"]),
        agent_seconds=seconds(result["agent_execution"]),
        verify=seconds(result["verifier"]),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path, help="Fresh evaluation directory, outside the task")
    parser.add_argument(
        "--report-only", action="store_true", help="Inspect existing results without starting jobs"
    )
    args = parser.parse_args()
    work = args.work.resolve()
    if work.is_relative_to(TASK.resolve()):
        parser.error("Choose an evaluation directory outside the task.")
    if not args.report_only:
        work.mkdir(parents=True, exist_ok=False)
        task, _ = reconstruct(work)
        env = dict(os.environ, HARBOR_TELEMETRY="0")
        version = subprocess.check_output(["harbor", "--version"], env=env, text=True).strip()
        if version != "0.25.0":
            raise RuntimeError(f"Expected Harbor 0.25.0, found {version}")
    rows = []
    for i in range(1, 6):
        for agent in ("oracle", "nop"):
            name = f"{agent}-{i:02}"
            if not args.report_only:
                subprocess.run(
                    [
                        "harbor",
                        "run",
                        "-p",
                        str(task),
                        "-a",
                        agent,
                        "-e",
                        "docker",
                        "-k",
                        "1",
                        "-n",
                        "1",
                        "--jobs-dir",
                        str(work / "jobs"),
                        "--job-name",
                        name,
                        "--no-delete",
                        "--quiet",
                    ],
                    env=env,
                    check=True,
                )
            rows.append(inspect_trial(work / "jobs" / name, agent))
    assert len({row["checksum"] for row in rows}) == 1
    assert len({row["trial_id"] for row in rows}) == len({row["job_id"] for row in rows}) == 10
    print(json.dumps(rows, indent=2))


if __name__ == "__main__":
    main()
