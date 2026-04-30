# Technical Architecture

## Overview

Praemonitus is currently implemented as a deterministic Python proof-of-concept pipeline. The repository emphasizes contract clarity, explainable scoring, and testable module boundaries.

The active code paths are:

1. `mapping`
2. `profiling`
3. `degradation`
4. `inference`

`ingestion` and `reporting` packages exist only as placeholders at this stage.

## Repository Structure

- `data/schemas/`: JSON Schema contracts for core payloads
- `data/samples/`: canonical sample payloads used by tests
- `src/praemonitus/`: implementation modules
- `tests/contract/`: schema and service contract tests
- `tests/integration/`: end-to-end pipeline test

## Execution Flow

### 1. Contract Boundary

The current contract boundary is enforced in tests rather than by a runtime ingestion module. Schema validation is performed against:

- PD event payload
- topology reference payload
- asset inventory payload
- health inference payload

### 2. Mapping Stage

`map_event_to_asset()` takes a single event and a topology reference document.

Internal logic:

- read the measurement point by `source_id`
- return an unmapped result when no measurement point exists
- score candidate assets using deterministic heuristics
- preserve multiple candidates in ranked order

Scoring signals:

- measurement-point membership
- bay match
- asset hint match
- topology list precedence

Outputs include both machine-readable values and explanation metadata.

### 3. Profiling Stage

`build_asset_profile()` takes an asset id and a list of mapped event results.

The current implementation extracts nested PD information directly from each event payload and computes simple arithmetic averages for:

- magnitude
- burst behavior
- transient density
- persistence
- pattern confidence
- event confidence
- mapping confidence

It also produces a combined `profile_confidence` and a coarse `trend_flag`.

### 4. Degradation Stage

`infer_degradation_state()` combines the profile with inventory metadata.

Normalization rules:

- asset age is normalized against a 40-year reference horizon
- minor failures are normalized against a 5-event reference ceiling
- transient density is normalized against `25 pulses/sec`

The stage returns:

- a scalar degradation score
- a banded degradation state
- a degradation confidence score
- a structured `degradation_drivers` object

### 5. Inference Stage

`infer_health()` converts the degradation result into the externally-facing health payload.

Current rules:

- health index is derived from degradation score
- risk bands mirror degradation thresholds
- confidence is blended from profile and degradation confidence
- prediction basis is fixed to insufficient historical evidence
- RUL and failure probabilities are set to `null`

## Testing Strategy

The current test suite validates three layers:

### Contract Tests

- schema files parse
- schema files are valid Draft 2020-12 schemas
- canonical samples validate against those schemas

### Service Tests

- mapping returns ranked candidates and explicit unmapped results
- profiling emits normalized summary fields
- degradation and health outputs follow the sample profile and asset inputs

### Integration Test

- the sample PD event, topology record, and asset inventory record run through the pipeline end to end

## Current Gaps

- runtime schema enforcement is not yet implemented in code
- the repository does not yet persist event history or profile history
- no batch orchestration or API layer exists
- no output serialization/reporting module is implemented yet
- deterministic heuristics are placeholders for future domain-calibrated or learned models
