from __future__ import annotations


def infer_health(
    profile: dict,
    degradation: dict,
    remaining_useful_life_days: int | None = None,
) -> dict:
    score = degradation.get("degradation_score", 0.0)
    health_index = max(1, min(100, int(round(100 - (score * 70)))))
    degradation_state = degradation.get("degradation_state", "healthy")
    profile_confidence = profile.get("profile_confidence", 0.0)
    degradation_confidence = degradation.get("degradation_confidence", 0.0)

    if score >= 0.85:
        risk_level = "critical"
    elif score >= 0.65:
        risk_level = "warning"
    elif score >= 0.35:
        risk_level = "watch"
    else:
        risk_level = "healthy"

    confidence_score = round((profile_confidence * 0.4) + (degradation_confidence * 0.6), 3)

    has_rul = remaining_useful_life_days is not None

    return {
        "asset_id": profile.get("asset_id"),
        "health_index": health_index,
        "risk_level": risk_level,
        "degradation_state": degradation_state,
        "confidence_score": confidence_score,
        "prediction_basis": "pd_history_trend" if has_rul else "insufficient_history",
        "remaining_useful_life_days": remaining_useful_life_days,
        "failure_probability": None,
        "explanation": (
            "Deterministic PoC scoring from PD magnitude, persistence, burst behavior, "
            "transient density, and basic asset metadata. RUL is estimated from PD history trend."
            if has_rul
            else
            "Deterministic PoC scoring from PD magnitude, persistence, burst behavior, "
            "transient density, and basic asset metadata with insufficient history for RUL."
        ),
    }
