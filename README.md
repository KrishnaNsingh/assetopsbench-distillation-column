# DC-01 ethanol purity alarm

A proposed AssetOpsBench task by Krishna Narayan Singh. An operator sees a low predicted distillate purity. The agent must determine what was known when a decision was due, reconcile the flow readings, cite its evidence and recommend the next check. A laboratory result establishes the quality of the sampled product. A meter comparison can identify an instrument discrepancy. [Proposal #707](https://github.com/ibm-foundation/AssetOpsBench/issues/707)

| Synthetic situation | Question the agent must resolve |
| --- | --- |
| An in-window assay is below the product minimum and flows reconcile | Does the independent measurement establish an excursion? |
| An in-window assay meets the minimum, flows disagree and a meter has an independent check | Which conclusion about the sampled product and meter can the operator defend? |
| Flows disagree and a lab report arrived during the alarm for an earlier sample | What remains unknown and which new measurement would resolve it? |

The industrial workflow draws on the seven operating inputs in the author's [Distillation Column Prediction project](https://github.com/KrishnaNsingh/Distillation-Column-Prediction). All 78 records, including model predictions, are synthetic. This advisory replay runs from recorded evidence and needs no dashboard, trained model, API access or plant connection.

## Develop locally

Use Git, uv and Python 3.12. The project pins Python 3.12.16 and locks Pytest and Ruff. Harbor runs in its own host environment. Later container checks require Docker with Linux containers, Compose and Bash for shell entry points. Native Windows is sufficient for the checks below.

With uv on PATH, run these commands from the repository root:

```sh
uv python install 3.12.16
uv sync --locked
uv run --locked python --version
uv run --locked python -m scripts.generate_fixtures --check
uv run --locked python -m scripts.validate_fixtures
uv run --locked pytest -q
uv run --locked ruff check .
uv run --locked ruff format --check .
```

In this Windows checkout, PowerShell can use the installed local tools directly:

```powershell
$env:UV_PYTHON_INSTALL_DIR = Join-Path $PWD '.tools/python'
$env:UV_CACHE_DIR = Join-Path $PWD '.tools/uv-cache'
$uv = '.\.tools\bootstrap\Scripts\uv.exe'
& $uv sync --locked
harbor --version
docker info --format '{{.OSType}} {{.ServerVersion}}'
docker compose version
```

To recreate the project-local bootstrap on a fresh Windows checkout with Python available, run `python -m venv .tools/bootstrap` and `.\.tools\bootstrap\Scripts\python.exe -m pip install uv==0.14.0`. Set the two environment variables and `$uv` above, then run `& $uv python install 3.12.16 --no-bin`, `& $uv sync --locked`, `& $uv venv .tools/harbor --python 3.12.16` and `& $uv pip install --python .tools/harbor/Scripts/python.exe harbor==0.25.0`. On Linux, use `uv venv .venv-harbor --python 3.12.16` and `uv pip install --python .venv-harbor/bin/python harbor==0.25.0` for the separate host.

## Status

Phase 2 delivers revision 1.0 of the [evidence snapshot](tasks/condition-monitoring/ethanol-purity-alarm/environment/data), a deterministic generator, and development tests for the input evidence. Generate into a fresh directory with `uv run --locked python -m scripts.generate_fixtures --output PATH`, then validate that directory with `uv run --locked python -m scripts.validate_fixtures --data PATH`. With no arguments the generator targets the task’s data directory. It validates a staged build before publishing, accepts an identical destination, and preserves differing existing files for review.

Phase 3 provides the reference solution, public answer schema and independent offline verifier. Phase 5 built separate Linux images and exercised the reviewed cases from an isolated candidate source snapshot. See the [verifier design](docs/verifier-design.md) and [packaging audit and reproduction commands](docs/phase5-packaging-audit.md). Native Harbor trials and clean release-commit verification are pending.

Read the [implementation plan](docs/implementation-plan.md) for the release gates, [architecture](docs/architecture.md) for packaging, [evidence contract](docs/evidence-contract.md) for the revision 1.0 data dictionary and [validation plan](docs/validation-plan.md) for acceptance controls.
