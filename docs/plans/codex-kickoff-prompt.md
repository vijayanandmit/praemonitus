# Codex Kickoff Prompt

You are starting implementation work for the `praemonitus/` repository.

Read these files first:

1. `README.md`
2. `docs/plans/2026-04-29-praemonitus-design.md`
3. `docs/plans/2026-04-29-praemonitus.md`
4. `docs/specs/functional-specification.md`
5. `docs/architecture/technical-architecture.md`
6. `docs/testbook/acceptance-testbook.md`
7. `docs/source-material/source-summary.md`

Your job is to implement the first milestone of Praemonitus:

- hardened specification
- normalized data contracts
- deterministic PoC skeleton
- contract tests
- integration pipeline stub

Work rules:

- Treat the repository as contract-first.
- Start from tests and schemas, not from speculative model logic.
- Use deterministic or heuristic logic only for the first implementation pass.
- Every major stage must emit explanation and confidence metadata where applicable.
- Do not invent production-grade RUL or failure probability behavior if the data basis is missing.
- If an assumption is unresolved, document it explicitly in the relevant file instead of hiding it in code.

Implementation priorities:

1. Create minimal importable package structure.
2. Add JSON schema drafts for PD events, inventory, topology, and health outputs.
3. Add sample payloads that reflect the normalized contract.
4. Implement `mapping`, `profiling`, `degradation`, and `inference` stubs.
5. Add contract and pipeline tests.
6. Tighten documentation as code makes assumptions concrete.

Expected system shape:

- `ingestion`: validate and normalize input payloads
- `mapping`: resolve measurement point to candidate assets
- `profiling`: aggregate mapped PD evidence by asset and time window
- `degradation`: derive a degradation state from profile history and asset attributes
- `inference`: produce health index, risk band, and conditional predictive fields
- `reporting`: serialize outputs for validation and demonstration

Constraints:

- The current source material does not yet support a production predictive model.
- Asset-level predictions require topology and inventory linkage.
- RUL and failure probability must remain conditional outputs tied to data sufficiency.
- The initial implementation must favor transparency over sophistication.

Definition of done for the first working pass:

- package installs locally
- schemas parse
- sample payloads exist
- mapping service returns ranked asset candidates with confidence
- pipeline stub produces a deterministic health output
- tests pass
- docs remain aligned with implemented behavior

