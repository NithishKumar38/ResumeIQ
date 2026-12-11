"""Deterministic weighted scoring engine.

Weights:
- Technical Skills: 35
- Experience: 20
- Education: 10
- Projects: 15
- Job Responsibilities: 15
- Certifications and Additional Skills: 5
Total: 100

The LLM does NOT invent the final score. This engine computes it
from evidence extracted by the parsing and matching modules.
"""
from typing import List
# Category weights (must sum to 100)
WEIGHTS = {
    "technical_skills": 35,
    "experience": 20,
    "education": 10,
    "projects": 15,
    "job_responsibilities": 15,
    "certifications": 5,
}


def compute_category_score(
    raw_score: float,
    weight: int,
) -> float:
    """Compute weighted category score, capped at the weight value."""
    return min(raw_score, float(weight))


def compute_total_score(category_scores: dict) -> dict:
    """Compute total score from individual category scores.

    Args:
        category_scores: dict with keys matching WEIGHTS and values 0-100
            representing the percentage achieved in each category.

    Returns:
        dict with weighted scores, total, and breakdown.
    """
    weighted = {}
    total = 0.0

    for category, weight in WEIGHTS.items():
        raw = category_scores.get(category, 0)
        # raw is 0-100 percentage; weighted = raw/100 * weight
        weighted_score = (raw / 100.0) * weight
        weighted[category] = round(weighted_score, 2)
        total += weighted_score

    total = min(total, 100.0)

    return {
        "category_weights": WEIGHTS,
        "weighted_scores": weighted,
        "total_score": round(total, 2),
        "max_score": 100,
    }


def explain_scores(
    category_scores: dict,
    total_score: float,
) -> List[dict]:
    """Generate human-readable explanations for each category score."""
    explanations = []
    for category, weight in WEIGHTS.items():
        raw = category_scores.get(category, 0)
        weighted = (raw / 100.0) * weight
        explanations.append({
            "category": category,
            "weight": weight,
            "raw_score": raw,
            "weighted_score": round(weighted, 2),
            "points_out_of": weight,
        })
    return explanations