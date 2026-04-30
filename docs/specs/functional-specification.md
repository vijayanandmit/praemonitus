# Functional Specification

## Scope

Praemonitus currently implements a deterministic proof-of-concept pipeline for PD-driven asset health assessment. The present repository milestone is intended to validate contracts, module boundaries, and explainable scoring behavior rather than deliver production predictive models.

Mandatory inputs for the current implementation:

- normalized PD event payloads
- topology measurement-point references
- asset inventory records

The current implementation does not calculate production-ready RUL or calibrated failure probabilities. Those outputs remain explicitly withheld when historical basis is insufficient.

## Input Contracts

### PD Event

The current event contract requires:

- identifiers: `event_id`, `source_id`, `sensor_id`, `bay_id`
- event metadata: `timestamp`, `phase`, `detected`, `pd_type`, `severity_level`
- primary PD metrics: `magnitude_index`, `pulse_energy`, `pulse_width_ns`, `phase_angle_deg`, `confidence_score`
- normalized nested sections:
  - `features`
  - `pattern_classification`
  - `temporal_statistics`
  - `electrical_context`
  - `quality`

### Topology Reference

The topology contract maps `source_id` values to measurement points. Each measurement point currently includes:

- `substation_id`
- `bay_id`
- `measurement_type`
- `candidate_assets`

### Asset Inventory Record

The asset contract currently includes:

- identifiers and placement: `asset_id`, `substation_id`, `bay_id`
- asset description: `asset_class`, `manufacturer`, `model`, `insulation_type`
- condition context: `installation_year`, `minor_failure_count`, `status`

## Core Functions

### 1. Asset Mapping

`mapping.service.map_event_to_asset()` resolves a PD event to one or more ranked asset candidates.

Current deterministic behavior:

- locate the measurement point by `source_id`
- score each candidate asset from the topology reference
- increase score when the event `bay_id` matches the measurement point bay
- increase score when the event `asset_hint_id` matches a candidate asset
- slightly prefer the first topology-listed candidate when scores are otherwise equal
- preserve ambiguity by returning ranked candidates instead of forcing a single asset

Current outputs:

- `measurement_point_found`
- `measurement_type`
- `measurement_substation_id`
- `measurement_bay_id`
- `asset_candidates`
- `mapping_confidence`
- `mapping_explanation`

Each candidate currently includes:

- `asset_id`
- `rank`
- `score`
- `score_reason`

### 2. Per-Asset PD Profiling

`profiling.service.build_asset_profile()` aggregates mapped PD evidence into a compact deterministic profile.

Current derived outputs:

- `event_count`
- `latest_severity`
- `latest_rate_trend`
- `average_magnitude_index`
- `average_burst_index`
- `average_transient_density_pulses_per_sec`
- `average_persistence_index`
- `average_pattern_confidence`
- `average_event_confidence`
- `average_mapping_confidence`
- `profile_confidence`
- `trend_flag`

Current trend logic:

- `elevated` when average magnitude is at least `0.75` or average persistence is at least `0.7`
- `watch` when average magnitude is at least `0.45`
- otherwise `stable`

### 3. Degradation Modelling

`degradation.service.infer_degradation_state()` converts the asset profile and inventory record into a deterministic degradation result.

Current scoring inputs:

- average PD magnitude
- average persistence
- average burst behavior
- normalized transient-density factor
- normalized asset-age factor
- normalized minor-failure factor

Current degradation score weights:

- magnitude: `0.35`
- persistence: `0.20`
- burst: `0.15`
- transient density: `0.15`
- asset age: `0.10`
- minor failures: `0.05`

Current degradation state bands:

- `critical` for score `>= 0.8`
- `warning` for score `>= 0.6`
- `watch` for score `>= 0.35`
- `healthy` otherwise

Current degradation outputs:

- `asset_id`
- `asset_class`
- `asset_age_years`
- `degradation_state`
- `degradation_score`
- `degradation_confidence`
- `degradation_drivers`

### 4. Health Inference

`inference.service.infer_health()` converts the profile and degradation result into a deterministic health output.

Current behavior:

- convert degradation score into a `1..100` health index using a linear penalty
- derive `risk_level` from degradation score bands
- compute `confidence_score` from profile confidence and degradation confidence
- explicitly emit `prediction_basis = "insufficient_history"`
- explicitly withhold `remaining_useful_life_days` and `failure_probability`

Current health outputs:

- `asset_id`
- `health_index`
- `risk_level`
- `degradation_state`
- `confidence_score`
- `prediction_basis`
- `remaining_useful_life_days`
- `failure_probability`
- `explanation`

## Current Limitations

- no ingestion validation service is implemented yet
- no streaming or persistence layer is implemented yet
- no historical life model exists for RUL or failure-probability calculation
- mapping uses deterministic heuristics and does not yet integrate full topology parsing or probabilistic models
