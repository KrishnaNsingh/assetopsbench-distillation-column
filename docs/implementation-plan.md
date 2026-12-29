# Implementation plan

Owner: Krishna Narayan Singh (KrishnaNsingh). Baseline checked 2026-12-28 against the upstream default branch `main`, commit `0b73f2ec39731d33e78cf61139af5dc46b5afc85`. The host pin is Harbor 0.25.0 and the required task schema is 1.4. [Host requirements](https://github.com/ibm-foundation/AssetOpsBench/blob/0b73f2ec39731d33e78cf61139af5dc46b5afc85/runtime/requirements-host.txt) · [Authoring guide](https://github.com/ibm-foundation/AssetOpsBench/blob/0b73f2ec39731d33e78cf61139af5dc46b5afc85/docs/scenario-contributions/authoring.md)

## Scope and submission state

Issue #707 is open. Its five comments include two earlier requests about a one-page Bridge proposal, Dhaval's December 15 fixture and controls request, his December 23 packaging and review guidance, and the owner's December 24 acknowledgement. The labels at inspection were `enhancement`, `External contribution` and `workflow`. The maintainer's welcome supports local preparation. Formal scope approval requires a maintainer to apply `proposal-approved`. Bridge submission status is unverified and separate from the repository gate. The auditor and model trials described in the thread are review context. [Issue and comments](https://github.com/ibm-foundation/AssetOpsBench/issues/707) · [Latest maintainer scope](https://github.com/ibm-foundation/AssetOpsBench/issues/707#issuecomment-8013009514)

The original project provides the operating context only. No weights or source datasets enter this package. Related proposal #868 also checks evidence available at a cutoff, but its pump case asks the agent to correct units and preserve a genuine low-flow alarm. DC-01 requests a diagnosis and operator follow-up. [Original project at inspected revision](https://github.com/KrishnaNsingh/Distillation-Column-Prediction/tree/2a6119eedfebc7a6e29ae2f7bcb4c7dd1595d48b) · [Issue #868](https://github.com/ibm-foundation/AssetOpsBench/issues/868)

## Milestones

Effort is an engineering estimate for one contributor, excluding external review and infrastructure delays.

| Phase | Depends on | Deliverable and exit criterion | Effort |
| --- | --- | --- | --- |
| 1. Foundation | Authoritative sources and host access | Pinned baseline, locked dev environment, native-parsed manifest and contracts | 0.5–1 day |
| 2. Evidence | Phase 1 design and domain review of proposed values | Three deterministic evidence bundles, machine-readable schemas and independently inspectable data checks | 1–2 days |
| 3. Grading | Accepted fixture contract | Oracle produces a valid artifact. Independent grader reconstructs decisions from immutable inputs and fails malformed answers cleanly | 1–2 days |
| 4. Controls | Grader and reviewed fixture | All positive/negative controls demonstrate expected outcomes and detect false accepts/rejects | 1 day |
| 5. Packaging | Stable inputs, outputs and controls | Source-built Linux images, executable LF entry points, isolated data, native static checks | 0.5–1 day |
| 6. Reproducibility | Complete package | Fresh oracle ×3 rewards 1, no-op ×1 reward 0, consistent checksums and usable diagnostics | 0.5–1 day |
| 7. Optional trials | Reviewed revision, explicit cost approval and credentials | Protocol, valid attempts, model results and infrastructure failures reported separately | 0.5–1 day plus runs |
| 8. Public review | Owner's rights/release decisions and reviewed source | Source pointer, test evidence, review findings and release-owner decision | 0.5 day plus review |

## Phase 2 delivery and Phase 3 handoff

Revision 1.0 implements the evidence contracts, generator and development checks below. The upstream default-branch SHA and issue labels were rechecked on December 28 and match the baseline above. The owner selected the initial synthetic parameters. Independent domain review remains open. The records cover a 30-minute alarm at five-minute cadence, with a cutoff 15 minutes after the end. The previously proposed one-minute cadence and ten-minute window were superseded by the Phase 2 brief.

Phase 3 implemented the oracle and separate evidence-based grader and pinned the nine input hashes. Local controls exercise claim support, permitted alternatives and unscored infrastructure failures. [Implementation and local checks](verifier-design.md). Use the Phase 4 control matrix to review grader behavior. Container and native-trial evidence follows in Phases 5–6.

### Phase 2 work order used for this revision

1. Review the sample-level claim, proposed operating ranges, purity threshold, absolute pressure basis, flow tolerance, independent meter check and timing with a domain reviewer. Record accepted units, decision rules and revision.
2. Translate the evidence tables and answer contract into versioned machine-readable schemas. Define CSV column types and decimal precision, UTC timestamp syntax, controlled terms, reference targets and nullability. Include the contract in the agent build without review notes.
3. Author three deterministic shifts with opaque identifiers, a tag dictionary, policy and cutoff per shift. Use hand-authored decimal inputs or a fixed-seed generator with stable ordering. Model each new shift independently. Generate in-window measurements, delayed reports and pre-window collection records using the declared time model. Keep filenames and IDs neutral.
4. Validate IDs, references, row completeness, unit/range checks, timestamp chronology, valid samples and snapshot selection. Independently review whether published records provide exactly the intended degree of support. Treat contradictions as fixture defects.
5. Run data-only regression checks on boundary and invalid fixture variants. Cover exact threshold, alarm endpoints, cutoff equality, late release and ambiguous snapshot ties. Keep variants and expected test outcomes outside the agent input directory.
6. Regenerate twice from clean directories, compare byte-level digests, inspect the public file list for answer leakage, and record generator/version and provenance. Hand the reviewed data and schema to Phase 3, keeping independent grader calculations outside generation code.

## Risks and review gates

| Risk | How to detect or resolve it |
| --- | --- |
| Certifying a whole shift from one sample | Phrase both instruction and status at sample level. Review evidence-to-claim mapping. |
| Late reports or mismatched flow snapshots silently change answers | Validate both clocks and synchronized rows. Exercise exact boundaries. |
| Reference and oracle share a mistake | Independent verifier implementation, analytical spot checks, adversarial and alternative valid outputs. |
| Public fixtures disclose diagnoses, restricted material or keys | Inspect filenames, images, metadata and release contents. Owner reviews source rights and distribution terms. |
| Host differences and changed upstream contracts | Use the recorded pins, image digests and native Linux trial results. Recheck upstream before submission. |

## Official contribution checklist

- [x] Existing proposal identifies the operator, asset, work product, industrial setting and three cases.
- [x] Select the published family and document intended inputs, capability evidence, offline grading and failure modes.
- [ ] Owner supplies applicable source rights, license, affiliation/conflicts and maintenance information. Clarify any remaining proposal-form fields in the existing thread.
- [ ] Maintainer records scope approval on the open issue.
- [ ] Build in a separate public task repository, link task PR to proposal, provide repository URL, full source SHA and exact task directory in #707. Include relevant controls, limitations and DCO sign-off.
- [ ] Submit a pointer-only PR with `.github/scenario-validation-request.toml` carrying repository, sha, task_path and proposal. A maintainer reviews the exact source and applies `scenario-validation-approved` to the request PR. A changed commit requires fresh review and label application.
- [ ] Pass static checks and native trials. Submit sanitized evidence for controls, valid alternatives and infrastructure issues.
- [ ] Domain and technical reviewers apply the rubric. Release owner decides acceptance and disclosure of reference material. Model trials require a separate budget.

[General contribution rules](https://github.com/ibm-foundation/AssetOpsBench/blob/0b73f2ec39731d33e78cf61139af5dc46b5afc85/CONTRIBUTING.md) · [Workflow](https://github.com/ibm-foundation/AssetOpsBench/blob/0b73f2ec39731d33e78cf61139af5dc46b5afc85/docs/scenario-contributions/README.md) · [Review rubric](https://github.com/ibm-foundation/AssetOpsBench/blob/0b73f2ec39731d33e78cf61139af5dc46b5afc85/docs/scenario-contributions/implementation-rubric.toml) · [Validation procedure](https://github.com/ibm-foundation/AssetOpsBench/blob/0b73f2ec39731d33e78cf61139af5dc46b5afc85/docs/scenario-contributions/validation.md) · [Proposal fields](https://github.com/ibm-foundation/AssetOpsBench/blob/0b73f2ec39731d33e78cf61139af5dc46b5afc85/.github/ISSUE_TEMPLATE/scenario-proposal.yml)

## Phase 4 handoff

Local robustness review reached a conditional GO for packaging. Include the nine reviewed public evidence files in the eventual source package and compare a clean checkout against the recorded digests. See the [Phase 4 audit](phase4-robustness-audit.md) for the tested controls and remaining limits.

## Phase 6 handoff

Five native Oracle and five native No-op trials produced the expected binary rewards on a reconstructed candidate. See the [native evaluation report](phase6-native-harbor-evaluation.md) for the candidate identity and remaining release checks. Optional model evaluation requires a separately agreed scope and budget.

## Phase 7A evaluation readiness

Share the existing native controls after clean release-commit verification. Agent-specific dependencies, model routing and budget must be agreed before the pilot. See the [evaluation plan](phase7-agent-evaluation-plan.md).
