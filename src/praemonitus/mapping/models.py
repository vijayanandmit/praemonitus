from dataclasses import asdict
from dataclasses import dataclass


@dataclass(frozen=True)
class AssetCandidate:
    asset_id: str
    rank: int
    score: float
    score_reason: str

    def to_dict(self) -> dict:
        return asdict(self)
