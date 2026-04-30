import json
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
