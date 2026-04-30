from __future__ import annotations

from datetime import datetime


def _average(values: list[float]) -> float:
    return sum(values) / len(values) if values else 0.0


def _event_timestamp(event: dict) -> datetime:
    timestamp = event.get("timestamp")
    if not timestamp:
        return datetime.min
    return datetime.fromisoformat(timestamp.replace("Z", "+00:00"))


def build_asset_profile(asset_id: str, mapped_events: list[dict]) -> dict:
    event_payloads = [entry.get("event", {}) for entry in mapped_events]
    magnitudes = [event.get("magnitude_index", 0.0) for event in event_payloads]
    burst_indexes = [
        event.get("features", {}).get("burst_index", 0.0)
        for event in event_payloads
    ]
    transient_densities = [
        event.get("features", {}).get("transient_density_pulses_per_sec", 0.0)
        for event in event_payloads
    ]
    persistence_indexes = [
        event.get("temporal_statistics", {}).get("persistence_index", 0.0)
        for event in event_payloads
    ]
    pattern_confidences = [
        event.get("pattern_classification", {}).get("pattern_confidence", 0.0)
        for event in event_payloads
    ]
    event_confidences = [event.get("confidence_score", 0.0) for event in event_payloads]
    mapping_confidences = [entry.get("mapping_confidence", 0.0) for entry in mapped_events]

    latest_event = max(event_payloads, key=_event_timestamp) if event_payloads else {}
    avg_magnitude = round(_average(magnitudes), 3)
    avg_burst = round(_average(burst_indexes), 3)
    avg_transient_density = round(_average(transient_densities), 3)
    avg_persistence = round(_average(persistence_indexes), 3)
    avg_pattern_confidence = round(_average(pattern_confidences), 3)
    avg_event_confidence = round(_average(event_confidences), 3)
    avg_mapping_confidence = round(_average(mapping_confidences), 3)
    profile_confidence = round(
        _average([avg_pattern_confidence, avg_event_confidence, avg_mapping_confidence]),
        3,
    )

    if avg_magnitude >= 0.75 or avg_persistence >= 0.7:
        trend_flag = "elevated"
    elif avg_magnitude >= 0.45:
        trend_flag = "watch"
    else:
        trend_flag = "stable"

    return {
        "asset_id": asset_id,
        "event_count": len(event_payloads),
        "latest_severity": latest_event.get("severity_level", "unknown"),
        "latest_rate_trend": latest_event.get("temporal_statistics", {}).get("rate_trend", "unknown"),
        "average_magnitude_index": avg_magnitude,
        "average_burst_index": avg_burst,
        "average_transient_density_pulses_per_sec": avg_transient_density,
        "average_persistence_index": avg_persistence,
        "average_pattern_confidence": avg_pattern_confidence,
        "average_event_confidence": avg_event_confidence,
        "average_mapping_confidence": avg_mapping_confidence,
        "profile_confidence": profile_confidence,
        "trend_flag": trend_flag,
    }
