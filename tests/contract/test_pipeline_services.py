import json
from datetime import datetime
from datetime import timezone
from pathlib import Path

from praemonitus.degradation.service import infer_degradation_state
from praemonitus.inference.service import infer_health
from praemonitus.mapping.service import map_event_to_asset
from praemonitus.profiling.service import build_asset_profile


def test_profile_includes_normalized_summary_fields() -> None:
    event = json.loads(Path("data/samples/pd_event.json").read_text())
    topology = json.loads(Path("data/samples/topology_reference.json").read_text())
    mapping = map_event_to_asset(event, topology)

    profile = build_asset_profile("TX-01", [mapping])

    assert profile["event_count"] == 1
    assert profile["average_burst_index"] == 0.74
    assert profile["average_persistence_index"] == 0.79
    assert profile["trend_flag"] == "elevated"
    assert profile["profile_confidence"] > 0.8


def test_profile_uses_latest_event_by_timestamp_not_input_order() -> None:
    newer_event = json.loads(Path("data/samples/pd_event.json").read_text())
    older_event = json.loads(Path("data/samples/pd_event.json").read_text())
    older_event["timestamp"] = "2026-04-28T12:00:00Z"
    older_event["severity_level"] = "low"
    older_event["temporal_statistics"]["rate_trend"] = "stable"

    profile = build_asset_profile(
        "TX-01",
        [{"event": newer_event, "mapping_confidence": 0.95}, {"event": older_event, "mapping_confidence": 0.95}],
    )

    assert profile["latest_severity"] == "high"
    assert profile["latest_rate_trend"] == "increasing"


def test_degradation_and_health_follow_profile_and_asset_inputs() -> None:
    event = json.loads(Path("data/samples/pd_event.json").read_text())
    topology = json.loads(Path("data/samples/topology_reference.json").read_text())
    asset_record = json.loads(Path("data/samples/asset_inventory_record.json").read_text())
    mapping = map_event_to_asset(event, topology)
    profile = build_asset_profile("TX-01", [mapping])

    degradation = infer_degradation_state(profile, asset_record)
    health = infer_health(profile, degradation)

    assert degradation["degradation_state"] == "warning"
    assert degradation["degradation_score"] >= 0.6
    assert health["risk_level"] == "warning"
    assert health["prediction_basis"] == "insufficient_history"
    assert health["remaining_useful_life_days"] is None


def test_degradation_uses_runtime_current_year_for_asset_age() -> None:
    current_year = datetime.now(timezone.utc).year
    profile = {
        "asset_id": "TX-01",
        "event_count": 1,
        "average_magnitude_index": 0.5,
        "average_persistence_index": 0.5,
        "average_burst_index": 0.5,
        "average_transient_density_pulses_per_sec": 10.0,
        "profile_confidence": 0.8,
    }
    asset_record = {"asset_class": "transformer", "installation_year": current_year - 10, "minor_failure_count": 0, "status": "in_service"}

    degradation = infer_degradation_state(profile, asset_record)

    assert degradation["asset_age_years"] == 10
