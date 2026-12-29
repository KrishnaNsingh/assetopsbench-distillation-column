"""Synthetic development records for the offline analysis and reward provenance control."""

import json
import shutil
import tomllib

import pytest
from test_reference_solution import PRIVATE, TASK, run_grader

from scripts.analyze_agent_trials import analyze, markdown, outcome, wilson


def test_independent_reward_directory(tmp_path):
    # Mirror the declared directory transfer using isolated synthetic filesystems.
    source = tmp_path / "agent"
    verifier = tmp_path / "verifier"
    scratch = source / "logs/verifier/reward.txt"
    scratch.parent.mkdir(parents=True)
    scratch.write_text("1")
    (source / "app/output").mkdir(parents=True)
    artifacts = tomllib.loads((TASK / "task.toml").read_text())["artifacts"]
    for artifact in artifacts:
        relative = artifact.lstrip("/")
        shutil.copytree(source / relative, verifier / relative)
    assert not (verifier / "logs/verifier/reward.txt").exists()
    reward, diag = run_grader(
        PRIVATE / "verifier.py", verifier / "app/output/answer.json", verifier / "logs/verifier"
    )
    assert (reward, diag["status"]) == ("0", "missing_answer")
    assert scratch.read_text() == "1"


@pytest.mark.parametrize(
    ("error", "status"),
    [
        ("AgentTimeoutError", "agent_timeout"),
        ("AgentSetupTimeoutError", "setup_failure"),
        ("AuthenticationError", "infrastructure_failure"),
        ("UnknownError", "exception_needs_review"),
    ],
)
def test_synthetic_exception_precedes_reward(error, status):
    assert (
        outcome(
            {
                "exception_info": {"exception_type": error},
                "verifier_result": {"rewards": {"reward": 0}},
            }
        )
        == status
    )


def test_offline_summary(tmp_path):
    trial = tmp_path / "job" / "trial"
    (trial / "verifier").mkdir(parents=True)
    data = {
        "task_name": "ethanol-purity-alarm",
        "agent_info": {"name": "synthetic", "model_info": {"name": "demo"}},
        "started_at": "2026-01-01T00:00:00Z",
        "finished_at": "2026-01-01T00:00:03Z",
        "verifier_result": {"rewards": {"reward": 0}},
        "agent_result": {"n_input_tokens": 20, "cost_usd": 0},
    }
    (trial / "result.json").write_text(json.dumps(data))
    (trial / "verifier/diagnostics.json").write_text('{"status":"missing_answer"}')
    nested = trial / "artifacts"
    nested.mkdir()
    (nested / "result.json").write_text('{"fake":"ignore"}')
    (row,) = analyze(tmp_path)
    assert row["scored"] == row["attempts"] == 1 and row["passes"] == 0
    assert row["duration_seconds"]["mean"] == 3
    assert row["diagnostics"]["citations"] == {"eligible": 3, "correct": 0, "rate": 0}
    assert row["usage"]["cost_usd"] == {"sum": 0, "reported": 1}
    assert row["usage"]["n_output_tokens"]["sum"] is None
    assert "synthetic" in markdown([row])
    assert wilson(0, 0) is None and wilson(1, 3) == pytest.approx([0.06149, 0.79234], abs=0.0001)
