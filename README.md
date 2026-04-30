# Praemonitus

Praemonitus is a predictive failure and grid health intelligence concept centered on Partial Discharge (PD)-driven asset health assessment.

This repository currently represents the first milestone of the project: an implementation-ready baseline that turns an early concept package into a coherent, testable proof-of-concept repository.

## What This Repository Demonstrates

The current repo is intentionally not a production predictive system. It demonstrates:

- normalized input and output contracts
- a deterministic asset-mapping stub
- per-asset PD profiling
- deterministic degradation scoring
- deterministic health inference
- specification, architecture, and acceptance-test documentation
- executable tests backed by canonical sample payloads

The main purpose of this milestone is to remove ambiguity from the concept, define the interfaces, and prove the shape of the future system before introducing learned models or live integrations.

## Current Pipeline

The implemented proof-of-concept pipeline is:

1. `mapping`
   Resolve a PD event to one or more candidate assets using `source_id`, topology, `bay_id`, and optional `asset_hint_id`.
2. `profiling`
   Aggregate mapped PD evidence into per-asset summaries such as magnitude, burst behavior, persistence, transient density, and profile confidence.
3. `degradation`
   Combine the PD profile with asset metadata such as age and failure history to derive a deterministic degradation state.
4. `inference`
   Convert the degradation result into a health index, risk level, confidence score, and explicitly withheld predictive fields where historical basis is insufficient.

## What Is Implemented

Implemented in code:

- JSON schemas for PD events, topology references, asset inventory records, and health inference outputs
- sample payloads in `data/samples/`
- deterministic service modules in `src/praemonitus/`
- contract and integration tests in `tests/`

Implemented in documentation:

- functional specification
- technical architecture
- acceptance testbook
- design and implementation planning docs

## What Is Deliberately Deferred

Not implemented yet:

- runtime ingestion validation service
- streaming ingestion or persistence
- learned degradation or health models
- calibrated RUL and failure probability
- external API or UI layer
- production reporting/export module

These remain deferred because the source material still lacks the historical labels, operational envelope, and validation criteria required to support them responsibly.

## Repository Layout

- `docs/specs/`: functional specification
- `docs/architecture/`: technical architecture
- `docs/testbook/`: acceptance scenarios and expected outcomes
- `docs/plans/`: design doc, implementation plan, and kickoff prompt
- `docs/source-material/`: summary of the original source package
- `data/schemas/`: normalized JSON Schema contracts
- `data/samples/`: canonical sample payloads used by tests
- `src/praemonitus/`: deterministic PoC modules
- `tests/`: contract and integration tests

## Current Quality Bar

The repository is currently built around three expectations:

- contract-first development
- deterministic and explainable behavior
- explicit withholding of unsupported predictive outputs

The code reflects those decisions by:

- ranking candidate assets instead of hiding ambiguity
- deriving profile recency from event timestamps
- deriving asset age from the runtime current year instead of a fixed constant
- returning `prediction_basis = "insufficient_history"` when RUL and failure probabilities are not defensible

## How To Run

From the repository root:

```bash
.venv/bin/python -m pytest -q
```

Current expected result:

```text
12 passed
```

## Recommended Next Steps

1. Add a real ingestion module that validates incoming payloads against the JSON schemas at runtime.
2. Add reporting and output serialization modules for demonstrations and downstream integration.
3. Introduce persistent event history and multi-event profile windows.
4. Define the historical-label strategy required for RUL and failure-probability modelling.
5. Replace deterministic heuristics with calibrated domain models once the data basis is available.
