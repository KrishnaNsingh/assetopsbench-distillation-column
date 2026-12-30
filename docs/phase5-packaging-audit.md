# Phase 5 packaging audit

**GO for Phase 6 testing.** The two Linux images built from an isolated candidate source checkout. Direct offline Docker execution produced the reviewed answer and distinguished invalid submissions from trusted-input failures. Native Harbor trial results and a clean checkout of the eventual release commit remain outstanding.

## Source and environment

The starting local HEAD was `a172c533f7b5b1437d8a2ba1adcf06857bafb779`. The initial real index had no staged changes. Under the sandbox owner Git enumerated nine untracked evidence files and no other changes. Under the developer account Git initially reported a permission warning and could not enumerate those files.

Reviewed the upstream contribution guide, authoring instructions, implementation rubric, validation requirements, runtime guide and host requirements at main commit `0b73f2ec39731d33e78cf61139af5dc46b5afc85`. Both maintainer comments were accessible through GitHub's API. The selected arithmetic-control example at `e0ca6577900fbad91eaa20d44b28effc197427eb` has distinct source-built agent and verifier images. The upstream pins Harbor 0.25.0 and uses task schema 1.4. [Contribution guide](https://github.com/ibm-foundation/AssetOpsBench/blob/0b73f2ec39731d33e78cf61139af5dc46b5afc85/docs/scenario-contributions/README.md) · [Authoring](https://github.com/ibm-foundation/AssetOpsBench/blob/0b73f2ec39731d33e78cf61139af5dc46b5afc85/docs/scenario-contributions/authoring.md) · [Runtime](https://github.com/ibm-foundation/AssetOpsBench/blob/0b73f2ec39731d33e78cf61139af5dc46b5afc85/docs/harbor-runtime.md) · [Pinned example](https://github.com/DhavalRepo18/assetopsbench-synthetic-workflow-smoke/tree/e0ca6577900fbad91eaa20d44b28effc197427eb/tasks/synthetic/arithmetic-control) · [December 15 feedback](https://github.com/ibm-foundation/AssetOpsBench/issues/707#issuecomment-7724233765) · [December 23 feedback](https://github.com/ibm-foundation/AssetOpsBench/issues/707#issuecomment-8013009514)

Windows NT 10.0.26300, WSL default version 2, Docker Desktop 4.103.0, client and server 29.10.2, context `desktop-linux`, Linux/amd64 server, uv 0.14.0, host and container Python 3.12.16, standalone Harbor 0.25.0. Drive D had approximately 226 GiB free at preflight. The sandbox account could see the Docker CLI but lacked daemon access. Docker checks used the developer's existing Desktop context.

## Evidence access and candidate source

The public directory was populated, with no junction or reparse target. Its protected ACL disabled parent inheritance. Only OWNER RIGHTS, SYSTEM and administrators had access, and the owner was the sandbox account. Running Git as the developer reproduced the warning. The repair added one inheritable read-and-execute grant for that developer to this data directory only. A subsequent developer-account Git status enumerated all nine names without warning, Git read a sample blob, and the per-file digest test passed under that account.

All nine public files are eligible for inclusion and remain untracked in the real repository. The nine trusted copies and the private hash manifest are tracked. No Git ignore rule matched a reviewed public file. The generator uses a temporary staged directory before renaming a fresh generated dataset into place, which is consistent with the observed protected ACL. The original creation event was not observed. Existing CSV/JSON and shell/Dockerfile attributes enforce LF. No ignore or attribute change was needed to include the evidence.

The smoke script initializes a disposable Git repository, stages an explicit candidate file inventory there, records both shell scripts as 100755, and checks the index out into a second, clean directory with `core.autocrlf=true`. The real index records 100644 on both scripts. When preparing a release, explicitly record 100755 on both scripts in the release index. The smoke check compares nine public and nine private files with the original per-file SHA-256 record and validates the 78 records from the reconstructed source. Only those clean build contexts feed Docker. The reconstruction establishes package sufficiency for these checks. It does not identify a release commit. [Approved digests](validation-plan.md#revision-10-verification-record)

## Task and runtime boundary

```text
ethanol-purity-alarm/
  README.md  instruction.md  task.toml
  environment/  Dockerfile  .dockerignore  answer.schema.json  data/<9 files>
  solution/     solve.sh  solve.py
  tests/        Dockerfile  .dockerignore  test.sh  verifier.py  answer_contract.py
                reference/<9 files and sha256.json>
```

Both images use the official multi-platform `python:3.12-slim-bookworm@sha256:632b142d1919e68b62ff253ce73cec78dc0ea7ae7809f096f50e36311ac3d0b2`. Runtime code uses the Python standard library. Build steps install no application dependencies. Each build context uses a default-deny Docker ignore file with named inputs. The agent uses UID 10001, account `analyst`, with a home directory. The manifest names this user explicitly. Both manifest environments specify no network. The agent gets 2 CPUs, 2048 MB and 600 seconds. The separate grader gets 1 CPU, 1024 MB and 120 seconds. Both build timeouts are 600 seconds.

| Resource | Initial agent image | Oracle smoke | Separate verifier |
| --- | --- | --- | --- |
| Operator instruction | Harbor supplies the instruction | Reference program reads public inputs | Outside grader image |
| Evidence and public schema | Root-owned, readable in /app | Same data | Private digest-pinned evidence under /tests/reference |
| Answer | Empty writable /app/output | Writes /app/output/answer.json | Reads transferred artifact as JSON |
| Solution | Absent | Read-only test mount under /solution | Absent |
| Grading code and rewards | Absent | Absent | Bundled /tests/test.sh and Python modules, writes /logs/verifier |
| Development controls and previous outputs | Outside build allowlist | Outside build allowlist | Outside build allowlist |

Harbor's installed OracleAgent selects and uploads the solution only for oracle execution. Its separate verifier resolver selects the task tests directory as the verifier build definition. The declared artifact is /app/output. Bash entry points use strict error propagation, quoted script-relative Python paths and exec. The verifier Dockerfile installs its entry point as 0755. Direct Docker controls used read-only mounts for the solution and submitted artifact. Native artifact selection, transport, log mounts and fresh trial isolation still require execution under Harbor. [Harbor task lifecycle](https://docs.harborframework.com/tasks/overview)

The synthetic telemetry, assay and meter files already supply the required links, independent observation times and cutoff clock. Standard file tools can answer the complete task offline. Adding an MCP service would add state initialization without supplying new evidence. See the [service assessment](architecture.md#existing-mcp-services).

## Direct Docker and static checks

The full development suite passed before packaging (246 tests, 89.52 s) and on the final manifest (246 tests, 77.91 s). This includes the 30 industrial counterfactual combinations, three local reference executions, missing-answer and incorrect-submission controls. Fixture drift, fixture validation, offline lock consistency, Ruff lint and format, JSON Schema validation of the reference answer, and whitespace checks passed. Standalone Harbor lint with all rules returned an empty findings array. The manifest passed the CLI-exported schema and Harbor's Task loader recognized separate verification.

The final run built `assetops-ethanol-environment:phase5-1374754da76e4e47bcd7b3beb8b8c4c3` and `assetops-ethanol-tests:phase5-1374754da76e4e47bcd7b3beb8b8c4c3`. These run-specific tags were removed after verification. BuildKit reused layers on the final run.

| Check | Executed result |
| --- | --- |
| A. Build | Both Dockerfile build checks and both image builds passed. |
| B. Evidence | Image contained exactly the nine approved digests and readable schema. |
| C. Output | Non-root user wrote /app/output/answer.json in a fresh container. Data files, data directory, schema and /app were unwritable to that user. |
| D. Initial filesystem | /app contained only data, schema and empty output. Scan of the accessible filesystem found no designated private task filenames. /solution and /tests were absent. Build allowlists exclude repository history, local caches and development artifacts. |
| E. Reference | Container answer byte-identical to local and reviewed SHA-256 536c2e93a3803b89a3e13c107cf896136803549538d53d387ad0ab230efd6c0e. All three reviewed decisions therefore reproduced. |
| F. Valid | Reward 1. |
| G. Missing | Reward 0 and missing_answer diagnostic. |
| H. Invalid | Unsupported FT-103 attribution, historical sample used for current quality and substituted S-17 gap of 0.2 each scored 0, with the expected failed predicate. |
| I. Trusted failures | Corrupt and missing trusted assay files in disposable overrides each exited 1 with trusted_reference_error and cleared both stale reward formats. |
| J. Clean source | Both builds and all controls used the reconstructed package. Temporary tags and test directories were removed. |

The initial build found a Debian group-name conflict with the proposed account name operator. Changing the dedicated account name to analyst resolved the build failure. Harbor's all-rules lint then flagged an implicit agent user despite Docker USER. Setting agent.user explicitly aligned the manifest with the tested image. The smoke script checks their agreement. The directory access repair, build account and manifest declaration are packaging changes. The evidence and grading implementations retain their reviewed bytes and behavior.

## Reproduce

Run these commands from the repository root in PowerShell under the Windows account with Docker Desktop access. The final command reconstructs the candidate source, runs Dockerfile checks, builds temporary named images, executes A through J offline and removes its temporary tags. Registry access is required to obtain an uncached base image.

```powershell
$t = 'tasks/condition-monitoring/ethanol-purity-alarm'
$p = '.venv/Scripts/python'
docker context show
docker version
wsl --status
uv --version
harbor --version
harbor lint --select ALL --json $t
harbor tasks schema | .tools/harbor/Scripts/python -c "import json,sys,tomllib; from jsonschema import Draft202012Validator as V; from pathlib import Path; from harbor.models.task.task import Task; t=Path(sys.argv[1]); V(json.load(sys.stdin)).validate(tomllib.loads((t/'task.toml').read_text())); assert Task.is_valid_dir(t); print(Task(t).name)" $t
git status --short -uall
git ls-files --others --exclude-standard -- "$t/environment/data"
git ls-files --stage -- "$t/solution/solve.sh" "$t/tests/test.sh" "$t/tests/reference"
git check-attr -a -- "$t/environment/data/assays.csv"
git diff --cached --name-only
git diff --check
$env:UV_CACHE_DIR=Join-Path $PWD '.tools/uv-cache'
$env:UV_PYTHON_INSTALL_DIR=Join-Path $PWD '.tools/python'
.tools/bootstrap/Scripts/uv lock --check --offline
& $p -m scripts.generate_fixtures --check
& $p -m scripts.validate_fixtures
& $p -m pytest -q
.venv/Scripts/ruff check .
.venv/Scripts/ruff format --check .
& $p -m scripts.smoke_packaging
```

On Linux with the locked development environment, the same smoke command is `uv run --locked python -m scripts.smoke_packaging`. On Windows the one-time access repair used `icacls <data-directory> /grant "<developer-account>:(OI)(CI)(RX)"` from the directory-owner context. No ACL modification is part of reproduction or packaging. The upstream CLI is invoked as `harbor`. The separate local Python environment is used only for library-level schema validation.

## Phase 6 handoff

Run the native oracle and no-op trials under the pinned Harbor runtime when Phase 6 is authorized. Inspect per-trial result files, effective mounts and networks, reset between attempts and artifact transport to the separate verifier. Confirm ordinary agent trials cannot see the oracle or previous logs. Before submission, include the nine public files and correct shell modes in an actual release commit and repeat the source and image checks from that exact SHA. Fixed public cases can be memorized. Docker isolation addresses the local execution boundary only.
