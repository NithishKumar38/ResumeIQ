"""Tests for project relevance matching robustness."""

from app.analysis.project_matcher import ProjectMatcher


def test_project_without_description_is_scored():
    # Projects parsed from a bare name have description=None and no technologies.
    results = ProjectMatcher().match(
        resume_projects=[{"name": "ResumeIQ", "description": None, "technologies": []}],
        job_technical_requirements=["python"],
    )
    assert len(results) == 1
    assert results[0]["relevance_score"] == 40


def test_missing_keys_are_tolerated():
    results = ProjectMatcher().match(
        resume_projects=[{"name": "Portfolio"}],
        job_technical_requirements=None,
    )
    assert results[0]["project_name"] == "Portfolio"


def test_technology_overlap_increases_score():
    results = ProjectMatcher().match(
        resume_projects=[
            {"name": "API", "description": "Built with Python and Docker", "technologies": []}
        ],
        job_technical_requirements=["python", "docker"],
    )
    assert results[0]["relevance_score"] == 60
