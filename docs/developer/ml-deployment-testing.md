# ML Developer Guide: Testing and Deployment

## Purpose

This document explains how an ML-oriented developer should work with the current Praemonitus repository, what can be tested today, and what “deployment” currently means for this proof-of-concept baseline.

## Current State of the Repository

Praemonitus is not yet an ML training repository. It is a deterministic PoC scaffold that provides:

- normalized contracts for core payloads
- canonical sample data
- a deterministic reference pipeline
- tests that define expected behavior

That baseline is useful for ML work because it defines the interfaces that future learned models must satisfy.

## Current Pipeline Components

Implemented:

- `mapping`: event-to-asset candidate resolution
- `profiling`: deterministic per-asset aggregation
- `degradation`: weighted degradation scoring
- `inference`: health-index and risk-level generation

Placeholder only:

- `ingestion`
- `reporting`

## Local Setup

From the repository root:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install pytest jsonschema
.venv/bin/python -m pip install -e .
```

If the environment already exists, only the editable install and tests are needed.

## Test Commands

Run the full suite:

```bash
.venv/bin/python -m pytest -q
```

Run only contract tests:

```bash
.venv/bin/python -m pytest tests/contract -q
```

Run only the end-to-end integration path:

```bash
.venv/bin/python -m pytest tests/integration/test_pipeline_stub.py -q
```

## What the Tests Validate

### Contract Layer

The contract tests verify:

- schema files parse
- schema files are valid Draft 2020-12 JSON Schemas
- canonical samples validate against their schemas

This is the first protection layer for future ML data pipelines.

### Service Layer

The service tests verify:

- single-candidate mapping behavior
- ambiguous mapping behavior
- explicit unmapped behavior
- normalized profile generation
- deterministic degradation behavior
- deterministic health inference behavior
- timestamp-aware latest-event handling
- runtime year-based asset age handling

### Integration Layer

The integration test verifies that the sample PD event, topology payload, and asset inventory record pass through the implemented pipeline and produce a final health output.

## How To Use This Repository for ML Work

Use the current deterministic services as the reference contract behavior, not as the final modelling approach.

Recommended workflow:

1. preserve the input and output payload contracts
2. add new tests before replacing deterministic logic
3. keep explanation and confidence fields in model outputs
4. preserve explicit handling of unsupported predictive fields
5. introduce learned components behind stable module boundaries

## Recommended ML Development Path

### Phase 1: Data Readiness

- add runtime ingestion validation
- add batch input loading
- add persistent event history
- define multi-event profile windows
- expand sample and fixture data

### Phase 2: Feature Pipeline

- formalize feature extraction from PD event history
- separate online and offline feature definitions
- track feature provenance and units
- define missing-data handling rules

### Phase 3: Model Development

- replace deterministic degradation scoring with a trainable model
- evaluate whether health inference should remain rule-based or become model-based
- gate RUL and failure probability behind explicit historical sufficiency criteria

### Phase 4: Validation

- calibration testing
- ranking performance for at-risk assets
- confidence quality assessment
- temporal backtesting against known asset outcomes

## Deployment Guidance for the Current PoC

At the current maturity level, “deployment” should be treated as controlled execution of the deterministic pipeline, not production release.

Recommended deployment pattern today:

- package installation in a Python virtual environment
- execution in batch mode against validated JSON payloads
- use sample payloads as smoke-test fixtures before any real data run

What is still missing before production-style deployment:

- runtime schema enforcement in code
- structured logging
- external configuration management
- persistence layer
- batch orchestration or service interface
- model artifact versioning
- monitoring and rollback strategy

## Suggested Near-Term Developer Tasks

1. Create an `ingestion` module that validates runtime payloads against `data/schemas/`.
2. Add a `reporting` module that serializes pipeline outputs consistently.
3. Introduce historical fixture sets containing multiple PD events per asset.
4. Add test coverage for multi-event profile windows and degraded confidence scenarios.
5. Define a model interface contract before introducing ML-specific code.

## Definition of a Good Next ML Milestone

A strong next milestone for an ML developer would be:

- validated batch ingestion
- reproducible feature generation from event history
- fixed training/evaluation dataset format
- baseline trainable degradation model
- side-by-side comparison against the current deterministic reference pipeline

