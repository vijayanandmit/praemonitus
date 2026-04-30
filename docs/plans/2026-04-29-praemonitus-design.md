# Praemonitus Design

**Goal:** establish an implementation-ready baseline for Praemonitus by converting the current concept package into a coherent repository containing a cleaned specification, architecture, testbook, normalized data contracts, and a PoC skeleton.

## Source Baseline

The workspace material consistently describes Praemonitus around four functions:

1. asset mapping
2. per-asset PD profiling
3. degradation modelling
4. health inference

The source material also shows persistent ambiguity in:

- event-to-asset join keys
- units and feature normalization
- confidence and data quality handling
- RUL and failure probability validation criteria
- non-functional requirements

The first repository milestone therefore focuses on reducing ambiguity rather than overstating predictive capability.

## Recommended Scope

The repository should target `specification + architecture + testbook + PoC skeleton`.

This means:

- document a normalized product definition
- define explicit module boundaries and contracts
- write acceptance scenarios for the core workflow
- scaffold the future implementation shape in code

This does not yet mean:

- shipping trained models
- claiming calibrated RUL or probability outputs
- integrating with a live PD application

## System Shape

The PoC is organized as a simple pipeline:

1. `ingestion`
   Accept normalized PD events, electrical context, topology, and asset inventory.
2. `mapping`
   Resolve incoming PD evidence to candidate assets with confidence and explanation metadata.
3. `profiling`
   Aggregate PD observations into rolling per-asset summaries, with recency derived from event timestamps rather than caller order.
4. `degradation`
   Convert historical PD profile trends plus asset attributes into a degradation state, including asset-age logic derived from the runtime current year rather than a fixed reference year.
5. `inference`
   Produce health index, risk band, and conditional RUL/failure probability outputs.
6. `reporting`
   Emit machine-readable and human-readable results for downstream validation.

## Repository Structure

```text
praemonitus/
  docs/
  data/
  src/praemonitus/
  tests/
```

The `docs/` tree owns the project definition. The `src/` tree owns the PoC skeleton. The `data/` tree owns schemas and sample payloads. The `tests/` tree validates contracts and core workflow behavior.

## Design Decisions

### 1. Deterministic-first PoC

The first working implementation should use deterministic or heuristic rules. That is the only defensible starting point while training labels and validation datasets remain undefined.

### 2. Contract-first development

JSON schemas and sample payloads should be treated as first-class artifacts. The documents repeatedly show that unclear interfaces are the largest delivery risk.

### 3. Conditional predictive outputs

RUL and failure probability must be optional outputs gated by data sufficiency rules. The system should never imply confidence it cannot support.

### 4. Confidence and explainability as core outputs

Every major stage should be able to emit confidence and explanation metadata, especially mapping and inference.

### 5. Time-aware deterministic behavior

Even in the deterministic PoC, time-derived fields should come from event timestamps and runtime dates, not from list ordering or hardcoded calendar constants.

## Open Assumptions

- PD events will need additional source and location identifiers beyond the current draft.
- Topology and inventory are mandatory dependencies for usable asset-level outputs.
- The first live integration should accept batch or file-based inputs before real-time streaming.
- Version 1 should defer advanced electrical-stress and harmonic modelling unless the user later promotes them into scope.

## Approval Outcome

The approved path is to create a repository that is immediately useful for specification hardening and PoC development, without pretending the unresolved analytics are production-ready.
