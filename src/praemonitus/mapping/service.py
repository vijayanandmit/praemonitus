from __future__ import annotations

from praemonitus.mapping.models import AssetCandidate


def _candidate_score(
    asset_id: str,
    candidate_index: int,
    event: dict,
    measurement_point: dict,
) -> tuple[float, str]:
    score = 0.4
    reasons: list[str] = ["measurement-point candidate"]

    if event.get("bay_id") and event.get("bay_id") == measurement_point.get("bay_id"):
        score += 0.3
        reasons.append("bay match")

    if event.get("asset_hint_id") and event.get("asset_hint_id") == asset_id:
        score += 0.25
        reasons.append("asset hint match")

    if candidate_index == 0:
        score += 0.05
        reasons.append("primary topology candidate")

    return min(round(score, 2), 1.0), ", ".join(reasons)


def map_event_to_asset(event: dict, topology: dict) -> dict:
    source_id = event.get("source_id")
    measurement_points = topology.get("measurement_points", {})
    measurement_point = measurement_points.get(source_id)

    if not measurement_point:
        return {
            "event_id": event.get("event_id"),
            "source_id": source_id,
            "measurement_point_found": False,
            "asset_candidates": [],
            "mapping_confidence": 0.0,
            "mapping_explanation": "no topology mapping found for source_id",
            "event": event,
        }

    ranked_candidates: list[AssetCandidate] = []
    for index, asset_id in enumerate(measurement_point.get("candidate_assets", [])):
        score, reason = _candidate_score(asset_id, index, event, measurement_point)
        ranked_candidates.append(
            AssetCandidate(
                asset_id=asset_id,
                rank=index + 1,
                score=score,
                score_reason=reason,
            )
        )

    ranked_candidates.sort(key=lambda candidate: (-candidate.score, candidate.rank, candidate.asset_id))
    asset_candidates = [
        AssetCandidate(
            asset_id=candidate.asset_id,
            rank=index + 1,
            score=candidate.score,
            score_reason=candidate.score_reason,
        ).to_dict()
        for index, candidate in enumerate(ranked_candidates)
    ]

    top_score = asset_candidates[0]["score"] if asset_candidates else 0.0
    second_score = asset_candidates[1]["score"] if len(asset_candidates) > 1 else None

    if not asset_candidates:
        confidence = 0.0
        explanation = "measurement point exists but has no candidate assets"
    elif second_score is None:
        confidence = min(0.99, round(top_score, 2))
        explanation = "single candidate resolved from measurement point and event context"
    else:
        confidence = round(max(0.0, top_score - second_score + 0.35), 2)
        explanation = "ranked candidate resolution from measurement point, bay, and asset hint context"

    return {
        "event_id": event.get("event_id"),
        "source_id": source_id,
        "measurement_point_found": True,
        "measurement_type": measurement_point.get("measurement_type"),
        "measurement_substation_id": measurement_point.get("substation_id"),
        "measurement_bay_id": measurement_point.get("bay_id"),
        "asset_candidates": asset_candidates,
        "mapping_confidence": confidence,
        "mapping_explanation": explanation,
        "event": event,
    }
