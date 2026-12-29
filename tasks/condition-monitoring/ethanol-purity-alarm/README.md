# DC-01 ethanol purity alarm

Human review notes for issue #707. One trial covers three shift investigations. Each revision 1.0 cutoff snapshot has 16 synchronized telemetry rows, four recorded predictions, two assays and one independent meter comparison. Build the agent image from `environment/` and the separate offline verifier from `tests/`. The oracle and verifier passed direct Docker controls. Native Harbor trials are pending. See the [grading contract](../../../docs/verifier-design.md) and [packaging audit](../../../docs/phase5-packaging-audit.md).

| Demand | Observable graded result | Eligible population per trial |
| --- | --- | --- |
| Quality assessment and time selection | Sample decision, eligible evidence and applicable exclusions | Three cases |
| Molar accounting | Gap and threshold classification from the selected snapshot | Three cases |
| Instrument attribution | Supported identification or explicit null | Three cases |
| Advisory response | Action consistent with what the evidence establishes | Three cases |
| Claim support | Every required claim group has appropriate source IDs | All required groups across the three cases |

Record unavailable diagnostic evidence separately. File reads and tool choices do not earn credit. All records are generated locally from explicit synthetic parameters. See the [data dictionary](../../../docs/evidence-contract.md) and [fixture checks](../../../docs/validation-plan.md). Public release rights and distribution of reference material require owner and reviewer decisions. [Proposal](https://github.com/ibm-foundation/AssetOpsBench/issues/707)
