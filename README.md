# DC-01 ethanol purity alarm

A low predicted ethanol purity triggers an investigation on a synthetic ethanol–water distillation column. In one Harbor trial, the agent reviews three independent shifts, reconciles external molar flows, cites the evidence available at each decision cutoff and writes an advisory action to `/app/output/answer.json`. Krishna Narayan Singh proposed this condition-monitoring task for AssetOpsBench. [Proposal #707](https://github.com/ibm-foundation/AssetOpsBench/issues/707)

| Reasoning challenge | Operator question |
| --- | --- |
| Product quality | Does an eligible independent sample support the prediction alarm? |
| Instrument attribution | Does a separate meter comparison identify a discrepancy when the flows disagree? |
| Timing and uncertainty | What can a lab report establish if the product was sampled before the alarm? |

All 78 records in dataset revision 1.0 are synthetic, including the predictions, assays and independent instrument checks. The author's earlier engineering project supplied the operating context. The benchmark uses recorded evidence and a separate offline verifier. [Original project](https://github.com/KrishnaNsingh/Distillation-Column-Prediction) · [Evidence contract](docs/evidence-contract.md)

## Quick start

From the repository root, use Git, uv and Python 3.12.16. The task is at [tasks/condition-monitoring/ethanol-purity-alarm](tasks/condition-monitoring/ethanol-purity-alarm). The development checks use the locked environment.

```sh
uv sync --locked
uv run --locked python -m scripts.validate_fixtures
uv run --locked python -m scripts.generate_fixtures --check
uv run --locked pytest -q
```

For native execution, use Docker with Linux containers and Compose, and the standalone Harbor 0.25.0 CLI. If needed, install the pinned CLI with `uv tool install --python 3.12 harbor==0.25.0`. Run these commands from a clean checkout using a fresh jobs directory.

```sh
harbor lint --select ALL --json tasks/condition-monitoring/ethanol-purity-alarm
harbor run -p tasks/condition-monitoring/ethanol-purity-alarm -a oracle -e docker -k 1 -n 1 --jobs-dir output/review --job-name oracle-01
harbor run -p tasks/condition-monitoring/ethanol-purity-alarm -a nop -e docker -k 1 -n 1 --jobs-dir output/review --job-name nop-01
```

## Validation and scope

The Phase 6 candidate earned reward 1 on five native Oracle trials and reward 0 on five native No-op trials. Phase 7A passed 252 development tests. The results establish local grading and artifact transport for the tested candidate. The three fixed shifts measure evidence-supported decisions on sampled product. Real-plant performance, generalization and model-agent success remain unmeasured. [Native trial results](docs/phase6-native-harbor-evaluation.md) · [Agent readiness](docs/phase7-agent-evaluation-plan.md)

Reviewers can start with the [operator instruction](tasks/condition-monitoring/ethanol-purity-alarm/instruction.md), [industrial audit](docs/industrial-audit.md), [verifier design](docs/verifier-design.md) and [packaging audit](docs/phase5-packaging-audit.md). The [validation plan](docs/validation-plan.md) contains the approved evidence digests.

The exact release commit still needs validation. A maintainer acknowledged the tmux and asciinema requirements for Terminus-2. Dependency provisioning remains open, and compatibility with Terminus-2 and Stirrup remains unverified.

## License and contribution

Copyright 2026 Krishna Narayan Singh

The original benchmark code, documentation and synthetic evidence are distributed under the Apache License, Version 2.0 (Apache-2.0). Third-party materials, including dependencies and container base images, retain their respective licenses. The architecture guide credits the packaging example. [License](LICENSE) · [Architecture](docs/architecture.md) · [Contributing](CONTRIBUTING.md)
