from __future__ import annotations

import json
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

from praemonitus.degradation.service import infer_degradation_state
from praemonitus.inference.service import infer_health
from praemonitus.mapping.service import map_event_to_asset
from praemonitus.profiling.service import build_asset_profile


def load_pd_events(path: str | Path) -> list[dict[str, Any]]:
    events = json.loads(Path(path).read_text())
    if not isinstance(events, list):
        raise ValueError("PD event batch must be a JSON array")
    return events


def validate_pd_events(
    events: list[dict[str, Any]],
    schema: dict[str, Any],
) -> list[dict[str, Any]]:
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    validation_errors: list[dict[str, Any]] = []

    for index, event in enumerate(events):
        for error in sorted(validator.iter_errors(event), key=lambda item: item.path):
            validation_errors.append(
                {
                    "event_index": index,
                    "event_id": event.get("event_id"),
                    "path": list(error.path),
                    "message": error.message,
                }
            )

    return validation_errors


def build_profiles_from_pd_events(
    events: list[dict[str, Any]],
    topology: dict[str, Any],
) -> dict[str, Any]:
    mapped_by_asset: dict[str, list[dict[str, Any]]] = defaultdict(list)
    unmapped_events: list[dict[str, Any]] = []

    for event in events:
        mapping = map_event_to_asset(event=event, topology=topology)
        if not mapping["measurement_point_found"] or not mapping["asset_candidates"]:
            unmapped_events.append(mapping)
            continue

        top_asset_id = mapping["asset_candidates"][0]["asset_id"]
        mapped_by_asset[top_asset_id].append(mapping)

    profiles = {
        asset_id: build_asset_profile(asset_id, mapped_events)
        for asset_id, mapped_events in mapped_by_asset.items()
    }

    return {
        "event_count": len(events),
        "mapped_event_count": sum(len(events) for events in mapped_by_asset.values()),
        "unmapped_event_count": len(unmapped_events),
        "mapped_by_asset": dict(mapped_by_asset),
        "profiles": profiles,
        "unmapped_events": unmapped_events,
    }


def index_asset_inventory(asset_inventory: dict[str, Any] | list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    if isinstance(asset_inventory, list):
        return {
            record["asset_id"]: record
            for record in asset_inventory
            if record.get("asset_id")
        }
    if asset_inventory.get("asset_id"):
        return {asset_inventory["asset_id"]: asset_inventory}
    return {}


def infer_health_from_profiles(
    profiles: dict[str, dict[str, Any]],
    asset_inventory: dict[str, Any] | list[dict[str, Any]],
    mapped_by_asset: dict[str, list[dict[str, Any]]] | None = None,
) -> dict[str, Any]:
    inventory_by_asset = index_asset_inventory(asset_inventory)
    health_by_asset: dict[str, dict[str, Any]] = {}
    degradation_by_asset: dict[str, dict[str, Any]] = {}
    missing_asset_records: list[str] = []

    for asset_id, profile in profiles.items():
        asset_record = inventory_by_asset.get(asset_id)
        if not asset_record:
            missing_asset_records.append(asset_id)
            continue

        degradation = infer_degradation_state(profile, asset_record)
        rul_days = None
        if mapped_by_asset is not None:
            rul_days = estimate_remaining_useful_life_days(mapped_by_asset.get(asset_id, []))
        degradation_by_asset[asset_id] = degradation
        health_by_asset[asset_id] = infer_health(
            profile,
            degradation,
            remaining_useful_life_days=rul_days,
        )

    return {
        "degradation_by_asset": degradation_by_asset,
        "health_by_asset": health_by_asset,
        "missing_asset_records": sorted(missing_asset_records),
    }


def _event_datetime(event: dict[str, Any]) -> datetime | None:
    timestamp = event.get("timestamp")
    if not timestamp:
        return None
    return datetime.fromisoformat(timestamp.replace("Z", "+00:00"))


def estimate_remaining_useful_life_days(mapped_events: list[dict[str, Any]]) -> int | None:
    event_points = []
    for mapping in mapped_events:
        event = mapping.get("event", {})
        event_time = _event_datetime(event)
        if event_time is None:
            continue
        event_points.append((event_time, event.get("magnitude_index", 0.0)))

    event_points.sort(key=lambda item: item[0])
    if len(event_points) < 30:
        return None

    first_time = event_points[0][0]
    span_days = (event_points[-1][0] - first_time).total_seconds() / 86400
    if span_days < 30:
        return None

    day_offsets = [
        (event_time - first_time).total_seconds() / 86400
        for event_time, _ in event_points
    ]
    magnitudes = [magnitude for _, magnitude in event_points]
    mean_day = sum(day_offsets) / len(day_offsets)
    mean_magnitude = sum(magnitudes) / len(magnitudes)
    numerator = sum(
        (day - mean_day) * (magnitude - mean_magnitude)
        for day, magnitude in zip(day_offsets, magnitudes)
    )
    denominator = sum((day - mean_day) ** 2 for day in day_offsets)
    if denominator == 0:
        return None

    slope_per_day = numerator / denominator
    if slope_per_day <= 0:
        return None

    latest_magnitude = magnitudes[-1]
    pre_breakdown_threshold = 0.95
    days_to_threshold = (pre_breakdown_threshold - latest_magnitude) / slope_per_day
    return max(0, int(round(days_to_threshold)))


def ingest_pd_event_batch(
    event_path: str | Path,
    topology_path: str | Path,
    schema_path: str | Path,
) -> dict[str, Any]:
    events = load_pd_events(event_path)
    topology = json.loads(Path(topology_path).read_text())
    schema = json.loads(Path(schema_path).read_text())

    validation_errors = validate_pd_events(events, schema)
    if validation_errors:
        return {
            "event_count": len(events),
            "validation_errors": validation_errors,
            "mapped_event_count": 0,
            "unmapped_event_count": 0,
            "mapped_by_asset": {},
            "profiles": {},
            "unmapped_events": [],
        }

    result = build_profiles_from_pd_events(events, topology)
    result["validation_errors"] = []
    return result


def ingest_pd_event_batch_to_health(
    event_path: str | Path,
    topology_path: str | Path,
    schema_path: str | Path,
    asset_inventory_path: str | Path,
) -> dict[str, Any]:
    result = ingest_pd_event_batch(
        event_path=event_path,
        topology_path=topology_path,
        schema_path=schema_path,
    )
    asset_inventory = json.loads(Path(asset_inventory_path).read_text())

    if result["validation_errors"]:
        result.update(
            {
                "degradation_by_asset": {},
                "health_by_asset": {},
                "missing_asset_records": [],
            }
        )
        return result

    health_result = infer_health_from_profiles(
        result["profiles"],
        asset_inventory,
        mapped_by_asset=result["mapped_by_asset"],
    )
    result.update(health_result)
    return result
