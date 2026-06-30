"""
Step 2 of the pipeline: finds candidate duplicate issues using a geo-radius prefilter
(cheap) followed by cosine similarity on Gemini embeddings (precise).
A match is only auto-flagged, never auto-merged — the user/authority confirms.
"""
import numpy as np
from geopy.distance import geodesic

from app.core.config import get_settings
from app.schemas.issue import DuplicateCandidate, DuplicateCheckResult, GeoPointModel

_settings = get_settings()


def _cosine_similarity(a: list[float], b: list[float]) -> float:
    a_arr, b_arr = np.array(a), np.array(b)
    denom = np.linalg.norm(a_arr) * np.linalg.norm(b_arr)
    if denom == 0:
        return 0.0
    return float(np.dot(a_arr, b_arr) / denom)


async def find_duplicates(
    new_geo: GeoPointModel,
    new_embedding: list[float],
    open_issues: list[dict],  # each: {id, geo: {lat,lng}, embedding: [...]}
) -> DuplicateCheckResult:
    candidates: list[DuplicateCandidate] = []

    for issue in open_issues:
        distance_m = geodesic(
            (new_geo.lat, new_geo.lng),
            (issue["geo"]["lat"], issue["geo"]["lng"]),
        ).meters

        if distance_m > _settings.DUPLICATE_RADIUS_METERS:
            continue

        similarity = _cosine_similarity(new_embedding, issue.get("embedding", []))
        if similarity >= _settings.DUPLICATE_SIMILARITY_THRESHOLD:
            candidates.append(
                DuplicateCandidate(
                    issue_id=issue["id"],
                    similarity_score=round(similarity, 4),
                    distance_meters=round(distance_m, 1),
                )
            )

    candidates.sort(key=lambda c: c.similarity_score, reverse=True)
    return DuplicateCheckResult(is_duplicate=len(candidates) > 0, candidates=candidates)
