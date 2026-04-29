from __future__ import annotations


def infer_health(profile: dict, degradation: dict) -> dict:
    score = degradation.get("degradation_score", 0.0)
    health_index = max(1, min(100, int(round(100 - (score * 70)))))
    degradation_state = degradation.get("degradation_state", "healthy")

    if score >= 0.85:
        risk_level = "critical"
    elif score >= 0.65:
        risk_level = "warning"
    elif score >= 0.35:
        risk_level = "watch"
    else:
        risk_level = "healthy"

    return {
        "asset_id": profile.get("asset_id"),
        "health_index": health_index,
        "risk_level": risk_level,
        "degradation_state": degradation_state,
        "confidence_score": 0.6,
        "prediction_basis": "insufficient_history",
        "remaining_useful_life_days": None,
        "failure_probability": None,
        "explanation": "deterministic PoC scoring from average PD magnitude",
    }
