"""Tests for resume section parsing (education, experience, projects)."""

from app.analysis.education_matcher import EducationMatcher
from app.analysis.experience_matcher import ExperienceMatcher
from app.analysis.project_matcher import ProjectMatcher
from app.extraction.resume_extractor import extract_structured


RESUME_TEXT = """Jane Doe
jane.doe@example.com
SUMMARY
Backend engineer with 4 years of experience building web services.

SKILLS
Python, FastAPI, PostgreSQL, Docker, AWS

EXPERIENCE
Senior Backend Engineer | Acme Corp | 2021 - Present
Built REST APIs with FastAPI and PostgreSQL for 200k users.
Led migration to Docker on AWS.

Software Engineer | Beta Ltd | 2019 - 2021
Developed Python microservices and automated tests.

EDUCATION
B.Tech in Computer Science, XYZ University, 2019

PROJECTS
ResumeIQ
Python and React application that analyzes resumes against job descriptions.

CERTIFICATIONS
AWS Certified Developer, 2022
"""


def test_parses_education():
    structured = extract_structured(RESUME_TEXT)
    assert len(structured.education) == 1
    assert "b.tech" in structured.education[0].degree.lower()
    assert "computer science" in (structured.education[0].field_of_study or "").lower()
    assert structured.education[0].graduation_year == "2019"


def test_parses_experience_entries():
    structured = extract_structured(RESUME_TEXT)
    assert len(structured.experience) == 2
    first = structured.experience[0]
    assert first.title == "Senior Backend Engineer"
    assert first.company == "Acme Corp"
    assert first.start_date == "2021"
    assert first.end_date == "Present"
    assert "FastAPI" in (first.description or "")


def test_parses_projects_and_technologies():
    structured = extract_structured(RESUME_TEXT)
    assert len(structured.projects) == 1
    project = structured.projects[0]
    assert project.name == "ResumeIQ"
    assert "python" in project.technologies
    assert "react" in project.technologies


def test_parses_certifications():
    structured = extract_structured(RESUME_TEXT)
    assert len(structured.certifications) == 1
    assert "AWS Certified Developer" in structured.certifications[0].name
    assert structured.certifications[0].date == "2022"


def test_matchers_produce_non_zero_scores():
    structured = extract_structured(RESUME_TEXT)
    experience = ExperienceMatcher().match(
        resume_experience=[e.model_dump() for e in structured.experience],
        job_required_experience="2 years",
    )
    education = EducationMatcher().match(
        resume_education=[e.model_dump() for e in structured.education],
    )
    projects = ProjectMatcher().match(
        resume_projects=[p.model_dump() for p in structured.projects],
        job_technical_requirements=["python", "docker"],
    )

    assert len(experience) == 2
    assert all(e["relevance_score"] > 0 for e in experience)
    assert education["score"] >= 90
    assert projects and projects[0]["relevance_score"] > 40
