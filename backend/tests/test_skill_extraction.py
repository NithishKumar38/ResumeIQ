"""Tests for skill vocabulary extraction and matching."""

from app.analysis.skill_matcher import SkillMatcher
from app.extraction.job_extractor import extract_structured as extract_job
from app.extraction.resume_extractor import extract_structured as extract_resume
from app.extraction.skill_extractor import extract_skills_from_text


JOB_TEXT = "Requirements: Python, FastAPI, SQL. Responsibilities: Build backend APIs. 2+ years experience."
RESUME_TEXT = (
    "Test User\nSoftware Engineer\nPython, FastAPI, SQL, React\n"
    "Experience: 3 years building web applications."
)


def test_detects_inline_technology_list():
    structured = extract_job(JOB_TEXT)
    assert "python" in structured.required_skills
    assert "fastapi" in structured.required_skills
    assert "sql" in structured.required_skills
    assert structured.required_experience == "2 years"


def test_section_header_skills_are_still_extracted():
    text = "Required Skills: Kubernetes, Terraform\n\nPreferred Skills: Go"
    structured = extract_job(text)
    assert "kubernetes" in structured.required_skills
    assert "terraform" in structured.required_skills
    assert "go" in {s.lower() for s in structured.preferred_skills}


def test_tools_are_detected():
    structured = extract_job("You will use Docker and Kubernetes daily.")
    assert "docker" in structured.technical_tools
    assert "kubernetes" in structured.technical_tools


def test_substring_false_positives_are_avoided():
    # "sql" must not be found inside "mysql"; "go" must not match "good".
    found = extract_skills_from_text("MySQL databases are good", ["sql", "go"])
    assert found == []


def test_symbol_skills_are_detected():
    found = extract_skills_from_text("C++ and C# and .NET experience", ["c++", "c#", ".net"])
    assert found == ["c++", "c#", ".net"]


def test_resume_skills_match_job_requirements():
    job = extract_job(JOB_TEXT)
    resume = extract_resume(RESUME_TEXT)

    result = SkillMatcher().match(
        resume_skills=resume.technical_skills,
        job_required_skills=job.required_skills,
        job_preferred_skills=job.preferred_skills,
    )

    assert {"python", "fastapi", "sql"}.issubset({s.lower() for s in result["matched"]})
    assert result["missing_required"] == []
