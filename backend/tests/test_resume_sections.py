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


# Two-column and date-on-its-own-line layouts are common in PDF exports:
# the role/project title sits on one line and the date range on the next.
LAYOUT_TEXT = """John Smith
john@example.com

EXPERIENCE
Software Developer Intern \u2013 Acme Consulting
Sep 2022 \u2013 Nov 2023
Web Development
\u2022 Built responsive forms using HTML, CSS, and JavaScript.
\u2022 Integrated Google Apps Script to automate workflows.
AI Engineer Intern \u2013 Beta Solutions
Jan 2023 \u2013 Apr 2023
Machine Learning
\u2022 Trained image models using Python.

PROJECTS
Classroom Assistant
Jun 2023
\u2022 Developed a voice assistant using Gemini API and SQLite.
and learning content.
\u2022 Integrated Faster-Whisper for speech recognition.
Moderation Platform
Feb 2023 \u2013 May 2023
\u2022 Built image moderation with FastAPI and NudeNet.

EDUCATION
RVS College of Engineering and Technology, Coimbatore, Tamilnadu
2022 \u2013 2026
B.E. Computer Science and Engineering
CGPA: 8.02/10

TECHNICAL ACHIEVEMENTS
\u2022 Winner \u2013 Cyberthon 2025.
"""


def test_parses_experience_when_date_is_on_its_own_line():
    structured = extract_structured(LAYOUT_TEXT)
    assert len(structured.experience) == 2
    first = structured.experience[0]
    assert first.title == "Software Developer Intern"
    assert first.company == "Acme Consulting"
    assert first.start_date == "Sep 2022"
    assert first.end_date == "Nov 2023"
    assert "Google Apps Script" in (first.description or "")
    second = structured.experience[1]
    assert second.title == "AI Engineer Intern"
    assert second.company == "Beta Solutions"


def test_parses_projects_when_dates_are_separate_lines():
    structured = extract_structured(LAYOUT_TEXT)
    names = [p.name for p in structured.projects]
    assert names == ["Classroom Assistant", "Moderation Platform"]
    assert "gemini" in structured.projects[0].technologies
    assert "fastapi" in structured.projects[1].technologies


def test_parses_multi_line_education():
    structured = extract_structured(LAYOUT_TEXT)
    assert len(structured.education) == 1
    education = structured.education[0]
    assert education.institution == "RVS College of Engineering and Technology"
    assert "b.e." in education.degree.lower()
    assert education.graduation_year == "2026"
    # "Coimbatore" contains "mba" as a substring but is not a degree.
    assert "coimbatore" not in education.degree.lower()


def test_parses_technical_achievements_heading():
    structured = extract_structured(LAYOUT_TEXT)
    assert structured.achievements == ["Winner \u2013 Cyberthon 2025."]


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
