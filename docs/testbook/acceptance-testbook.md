# Acceptance Testbook

## Objective

Validate that the first Praemonitus milestone is contract-consistent, deterministic, and explainable from normalized PD inputs through health inference output.

## Test Data Baseline

The current repository testbook is built around these canonical payloads:

- `data/samples/pd_event.json`
- `data/samples/topology_reference.json`
- `data/samples/asset_inventory_record.json`
- `data/samples/health_inference.json`

## Acceptance Scenarios

### Scenario 1: Schema Validity

Given the repository schema files, each schema must parse and pass Draft 2020-12 schema checks.

Pass condition:

- all files in `data/schemas/` are valid JSON schemas

### Scenario 2: Sample Contract Compliance

Given the canonical sample payloads, each sample must validate against its corresponding schema.

Pass condition:

- `pd_event.json` validates against `pd_event.schema.json`
- `topology_reference.json` validates against `topology_reference.schema.json`
- `asset_inventory_record.json` validates against `asset_inventory.schema.json`
- `health_inference.json` validates against `health_inference.schema.json`

### Scenario 3: Deterministic Single-Candidate Mapping

Given the sample event for `MU-01` and the sample topology reference, the mapping service must:

- find the measurement point
- return `TX-01` as the top candidate
- explain the score using measurement-point, bay, and asset-hint matches

Pass condition:

- `measurement_point_found` is `true`
- top candidate `asset_id` is `TX-01`
- mapping confidence is high

### Scenario 4: Deterministic Ambiguous Mapping

Given an event for `MU-02` with `asset_hint_id = "BUSH-02"`, the mapping service must preserve ambiguity but rank `BUSH-02` above `CB-02`.

Pass condition:

- more than one candidate is returned
- candidate ranking reflects the hint-aware score
- the response does not collapse ambiguity into a fake single-asset certainty

### Scenario 5: Explicit Unmapped Result

Given an event whose `source_id` does not exist in topology, the mapping service must return an explicit unmapped result.

Pass condition:

- `measurement_point_found` is `false`
- `asset_candidates` is empty
- `mapping_confidence` is `0.0`

### Scenario 6: Profile Generation

Given the sample mapped event, the profiling stage must produce a normalized profile summary.

Pass condition:

- `event_count` equals `1`
- average burst index equals sample burst index
- average persistence equals sample persistence
- `trend_flag` is `elevated`
- `profile_confidence` is populated

### Scenario 7: Deterministic Degradation State

Given the sample profile and asset inventory record, the degradation stage must produce a deterministic state and score using the implemented weighted formula.

Pass condition:

- `degradation_state` is `warning`
- `degradation_score` is at least `0.6`
- degradation drivers are included

### Scenario 8: Deterministic Health Output Withheld Predictive Fields

Given the sample profile and degradation result, the health inference stage must produce a valid health payload while withholding unsupported predictive outputs.

Pass condition:

- `risk_level` is `warning`
- `prediction_basis` is `insufficient_history`
- `remaining_useful_life_days` is `null`
- `failure_probability` is `null`

### Scenario 9: End-to-End Pipeline

Given the sample PD event, topology reference, and asset inventory record, the pipeline must execute end to end without manual intervention.

Pass condition:

- mapping, profiling, degradation, and inference all complete
- final health output identifies `TX-01`
- final health output includes `health_index`, `degradation_state`, and `confidence_score`

## Execution Commands

Run the current repository checks with:

```bash
.venv/bin/python -m pytest -q
```

Current expected outcome for the repository state after Task 5:

- all contract tests pass
- all service tests pass
- the integration pipeline test passes
