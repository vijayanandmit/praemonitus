from __future__ import annotations

from datetime import datetime
from datetime import timezone


def _clip(value: float, minimum: float = 0.0, maximum: float = 1.0) -> float:
    return max(minimum, min(maximum, value))


def infer_degradation_state(profile: dict, asset_record: dict) -> dict:
    current_year = datetime.now(timezone.utc).year
    installation_year = asset_record.get("installation_year", current_year)
    asset_age_years = max(0, current_year - installation_year)
    age_factor = _clip(asset_age_years / 40)
    failure_factor = _clip(asset_record.get("minor_failure_count", 0) / 5)
    transient_factor = _clip(
        profile.get("average_transient_density_pulses_per_sec", 0.0) / 25
    )

    score = (
        (profile.get("average_magnitude_index", 0.0) * 0.35) +
        (profile.get("average_persistence_index", 0.0) * 0.2) +
        (profile.get("average_burst_index", 0.0) * 0.15) +
        (transient_factor * 0.15) +
        (age_factor * 0.1) +
        (failure_factor * 0.05)
    )
    score = round(_clip(score), 3)

    if score >= 0.8:
        state = "critical"
    elif score >= 0.6:
        state = "warning"
    elif score >= 0.35:
        state = "watch"
    else:
        state = "healthy"

    confidence = round(
        _clip(
            (profile.get("profile_confidence", 0.0) * 0.7) +
            (0.2 if profile.get("event_count", 0) >= 1 else 0.0) +
            (0.1 if asset_record.get("status") == "in_service" else 0.0)
        ),
        3,
    )

    return {
        "asset_id": profile.get("asset_id"),
        "asset_class": asset_record.get("asset_class"),
        "asset_age_years": asset_age_years,
        "degradation_state": state,
        "degradation_score": score,
        "degradation_confidence": confidence,
        "degradation_drivers": {
            "magnitude_index": profile.get("average_magnitude_index", 0.0),
            "persistence_index": profile.get("average_persistence_index", 0.0),
            "burst_index": profile.get("average_burst_index", 0.0),
            "transient_density_factor": round(transient_factor, 3),
            "asset_age_factor": round(age_factor, 3),
            "minor_failure_factor": round(failure_factor, 3),
        },
    }
