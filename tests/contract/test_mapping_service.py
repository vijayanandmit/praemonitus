import json
from pathlib import Path

from praemonitus.mapping.service import map_event_to_asset


def test_map_event_to_asset_returns_ranked_candidate_for_sample_payload() -> None:
    event = json.loads(Path("data/samples/pd_event.json").read_text())
    topology = json.loads(Path("data/samples/topology_reference.json").read_text())

    result = map_event_to_asset(event=event, topology=topology)

    assert result["measurement_point_found"] is True
    assert result["asset_candidates"][0]["asset_id"] == "TX-01"
    assert result["asset_candidates"][0]["score_reason"] == (
        "measurement-point candidate, bay match, asset hint match, primary topology candidate"
    )
    assert result["mapping_confidence"] == 0.99


def test_map_event_to_asset_ranks_ambiguous_candidates_using_asset_hint() -> None:
    result = map_event_to_asset(
        event={
            "event_id": "evt-002",
            "source_id": "MU-02",
            "bay_id": "BAY-02",
            "asset_hint_id": "BUSH-02"
        },
        topology=json.loads(Path("data/samples/topology_reference.json").read_text()),
    )

    assert result["asset_candidates"][0]["asset_id"] == "BUSH-02"
    assert result["asset_candidates"][0]["rank"] == 1
    assert result["asset_candidates"][1]["asset_id"] == "CB-02"
    assert 0.35 <= result["mapping_confidence"] <= 1.0


def test_map_event_to_asset_reports_missing_measurement_point() -> None:
    result = map_event_to_asset(
        event={"event_id": "evt-003", "source_id": "MU-99", "bay_id": "BAY-99"},
        topology=json.loads(Path("data/samples/topology_reference.json").read_text()),
    )

    assert result["measurement_point_found"] is False
    assert result["asset_candidates"] == []
    assert result["mapping_confidence"] == 0.0
