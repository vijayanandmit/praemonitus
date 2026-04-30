import json
from collections import defaultdict
from pathlib import Path

from praemonitus.mapping.service import map_event_to_asset
from praemonitus.profiling.service import build_asset_profile
from praemonitus.degradation.service import infer_degradation_state
from praemonitus.inference.service import infer_health


def test_pipeline_stub_produces_health_index() -> None:
    event = json.loads(Path("data/samples/pd_event.json").read_text())
    topology = json.loads(Path("data/samples/topology_reference.json").read_text())
    asset_record = json.loads(Path("data/samples/asset_inventory_record.json").read_text())

    mapping = map_event_to_asset(
        event=event,
        topology=topology,
    )
    profile = build_asset_profile("TX-01", [mapping])
    degradation = infer_degradation_state(profile, asset_record)
    health = infer_health(profile, degradation)
    assert health["asset_id"] == "TX-01"
    assert health["degradation_state"] == "warning"
    assert health["health_index"] <= 100
    assert health["confidence_score"] > 0.0


def test_real_data_events_build_per_asset_profiles() -> None:
    events = json.loads(Path("data/real/pd_events.json").read_text())
    topology = json.loads(Path("data/samples/topology_reference.json").read_text())
    mapped_by_asset = defaultdict(list)

    for event in events:
        mapping = map_event_to_asset(event=event, topology=topology)

        assert mapping["measurement_point_found"] is True
        assert mapping["asset_candidates"]

        top_asset_id = mapping["asset_candidates"][0]["asset_id"]
        mapped_by_asset[top_asset_id].append(mapping)

    profiles = {
        asset_id: build_asset_profile(asset_id, mapped_events)
        for asset_id, mapped_events in mapped_by_asset.items()
    }

    assert profiles["TX-01"]["event_count"] == 6
    assert profiles["TX-01"]["trend_flag"] == "elevated"
    assert profiles["TX-01"]["average_magnitude_index"] == 0.847

    assert profiles["BUSH-02"]["event_count"] == 5
    assert profiles["BUSH-02"]["trend_flag"] == "watch"

    assert profiles["CB-02"]["event_count"] == 1
    assert profiles["CB-02"]["trend_flag"] == "watch"
