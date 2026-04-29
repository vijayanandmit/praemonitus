import json
from pathlib import Path

from praemonitus.mapping.service import map_event_to_asset
from praemonitus.profiling.service import build_asset_profile
from praemonitus.degradation.service import infer_degradation_state
from praemonitus.inference.service import infer_health


def test_pipeline_stub_produces_health_index() -> None:
    event = json.loads(Path("data/samples/pd_event.json").read_text())
    topology = json.loads(Path("data/samples/topology_reference.json").read_text())

    mapping = map_event_to_asset(
        event=event,
        topology=topology,
    )
    profile = build_asset_profile("TX-01", [mapping])
    degradation = infer_degradation_state(profile, {"asset_class": "transformer"})
    health = infer_health(profile, degradation)
    assert "health_index" in health
    assert health["degradation_state"] == "warning"
