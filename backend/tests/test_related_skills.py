"""Tests for related-skill matching and technical skill scoring."""

from app.analysis.score_engine import technical_skill_score
from app.analysis.skill_matcher import SkillMatcher


def test_related_skill_is_not_reported_missing():
    result = SkillMatcher().match(
        resume_skills=["python", "fastapi", "postgresql"],
        job_required_skills=["sql", "python", "fastapi"],
        job_preferred_skills=[],
    )
    assert "sql" in result["related"]
    assert "sql" not in result["missing_required"]
    assert set(result["matched"]) == {"python", "fastapi"}


def test_explicit_map_overrides_defaults():
    result = SkillMatcher(related_skill_map={"sql": ["snowflake"]}).match(
        resume_skills=["postgresql"],
        job_required_skills=["sql"],
        job_preferred_skills=[],
    )
    assert result["missing_required"] == ["sql"]


def test_case_insensitive_related_matching():
    result = SkillMatcher().match(
        resume_skills=["PostgreSQL"],
        job_required_skills=["SQL"],
        job_preferred_skills=[],
    )
    assert result["related"] == ["SQL"]


def test_technical_skill_score_counts_related_partially():
    assert technical_skill_score(matched=3, related=1, required_count=4) == 87.5
    assert technical_skill_score(matched=2, related=0, required_count=2) == 100.0
    assert technical_skill_score(matched=5, related=0, required_count=2) == 100.0
    assert technical_skill_score(matched=0, related=0, required_count=0) == 0.0
