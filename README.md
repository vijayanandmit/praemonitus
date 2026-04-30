# Praemonitus

Praemonitus is a predictive failure and grid health intelligence concept focused on Partial Discharge (PD)-driven asset health assessment.

This repository starts with the first milestone:

- specification hardening
- technical architecture
- testbook
- normalized data contracts
- PoC skeleton for the four core functions

## Repository Layout

- `docs/specs/`: cleaned product and functional specifications
- `docs/architecture/`: technical architecture and design notes
- `docs/testbook/`: acceptance scenarios and validation criteria
- `docs/plans/`: design and implementation planning
- `docs/source-material/`: summaries of the input artifacts
- `data/schemas/`: JSON schemas and contract drafts
- `data/samples/`: sample inputs and outputs
- `src/praemonitus/`: PoC package skeleton
- `tests/`: contract and integration tests

## Current Scope

The current repo does not claim production-ready predictive accuracy. It defines the system boundary, contracts, and PoC structure required to make later implementation testable.

## Immediate Next Steps

1. Finalize normalized input contracts for PD events, topology, inventory, and outputs.
2. Build deterministic PoC modules for mapping, profiling, degradation state, and health inference.
3. Add sample datasets and contract tests.

