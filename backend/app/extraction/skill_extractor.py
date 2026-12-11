"""Skill extraction and classification utilities.

Classifies skills into direct match, related skill, transferable skill,
or missing skill categories based on resume and job description content.
"""

from typing import List, Dict, Set


# Canonical lowercase vocabulary shared by resume and job-description
# extraction. Matching is case-insensitive and substring based, so multi-word
# entries and symbols such as "c++" work without extra tokenisation.
SKILL_VOCABULARY: List[str] = [
    # Languages
    "python", "javascript", "typescript", "java", "kotlin", "swift", "c++", "c#",
    "c", "ruby", "php", "go", "golang", "rust", "scala", "perl", "r", "matlab",
    "bash", "shell", "powershell", "sql", "pl/sql", "nosql",
    # Frontend
    "react", "react native", "angular", "vue", "svelte", "next.js", "nuxt",
    "redux", "tailwind", "bootstrap", "html", "css", "sass", "webpack", "vite",
    # Backend / frameworks
    "django", "flask", "fastapi", "spring", "spring boot", "express", "nestjs",
    "rails", "laravel", ".net", "asp.net", "graphql", "rest", "grpc", "microservices",
    # Data / databases
    "postgresql", "postgres", "mysql", "sqlite", "mongodb", "redis", "elasticsearch",
    "cassandra", "dynamodb", "oracle", "sql server", "snowflake", "bigquery",
    "pandas", "numpy", "scipy", "spark", "hadoop", "kafka", "airflow", "dbt",
    "tableau", "power bi", "looker",
    # ML / AI
    "machine learning", "deep learning", "nlp", "computer vision", "pytorch",
    "tensorflow", "scikit-learn", "keras", "langchain", "llm", "openai", "gemini",
    "hugging face", "transformers", "rag",
    # Cloud / DevOps
    "aws", "azure", "gcp", "google cloud", "docker", "kubernetes", "terraform",
    "ansible", "jenkins", "github actions", "gitlab ci", "ci/cd", "linux", "nginx",
    "serverless", "lambda", "s3", "ec2",
    # Practices / tooling
    "git", "github", "gitlab", "jira", "confluence", "agile", "scrum", "kanban",
    "tdd", "unit testing", "pytest", "jest", "selenium", "cypress", "postman",
    "oop", "data structures", "algorithms", "system design", "api design",
]

# Subset used to populate job "technical_tools" requirements.
TOOLS_VOCABULARY: List[str] = [
    "docker", "kubernetes", "terraform", "ansible", "jenkins", "github actions",
    "gitlab ci", "git", "github", "gitlab", "jira", "confluence", "postman",
    "webpack", "vite", "nginx", "linux", "aws", "azure", "gcp", "google cloud",
    "s3", "ec2", "lambda", "tableau", "power bi", "airflow", "dbt", "spark",
    "pytest", "jest", "selenium", "cypress",
]


def normalize_skill(skill: str) -> str:
    """Normalize a skill string for comparison."""
    return skill.strip().lower()


# Related skills used for partial matching when the resume lists an equivalent
# or closely related technology instead of the exact requirement.
DEFAULT_RELATED_SKILLS: Dict[str, List[str]] = {
    "sql": ["postgresql", "postgres", "mysql", "sqlite", "sql server", "oracle", "pl/sql"],
    "postgresql": ["sql", "postgres", "mysql"],
    "postgres": ["sql", "postgresql"],
    "mysql": ["sql", "postgresql"],
    "javascript": ["typescript", "react", "vue", "angular", "next.js"],
    "typescript": ["javascript"],
    "react": ["javascript", "react native", "next.js"],
    "angular": ["typescript", "javascript"],
    "vue": ["javascript", "typescript"],
    "next.js": ["react", "javascript"],
    "node.js": ["javascript", "express"],
    "aws": ["azure", "gcp", "google cloud"],
    "azure": ["aws", "gcp", "google cloud"],
    "gcp": ["aws", "azure", "google cloud"],
    "docker": ["kubernetes"],
    "kubernetes": ["docker"],
    "rest": ["graphql", "grpc"],
    "graphql": ["rest"],
    "machine learning": ["deep learning", "pytorch", "tensorflow", "scikit-learn"],
    "deep learning": ["machine learning", "pytorch", "tensorflow"],
    "pytorch": ["tensorflow", "machine learning"],
    "tensorflow": ["pytorch", "machine learning"],
    "ci/cd": ["jenkins", "github actions", "gitlab ci"],
    "jenkins": ["ci/cd", "github actions", "gitlab ci"],
    "github actions": ["ci/cd", "jenkins", "gitlab ci"],
}


def extract_skills_from_text(text: str, known_skills: List[str]) -> List[str]:
    """Extract known skills found in text using whole-token matching.

    Word boundaries are enforced so short names ("go", "r") and substrings
    ("sql" inside "mysql") do not create false positives. Skills containing
    symbols (c++, c#, .net) are handled by the same lookaround rules.
    """
    import re

    found: List[str] = []
    for skill in known_skills:
        pattern = rf"(?<![A-Za-z0-9+#.]){re.escape(skill)}(?![A-Za-z0-9+#])"
        if re.search(pattern, text, re.IGNORECASE):
            found.append(skill)
    return list(dict.fromkeys(found))


def classify_skills(
    resume_skills: List[str],
    job_required_skills: List[str],
    job_preferred_skills: List[str],
    related_skill_map: Dict[str, List[str]] | None = None,
) -> Dict[str, List[str]]:
    """Classify resume skills against job requirements.

    Returns:
        matched: direct skill matches
        related: skills that are related but not exact matches
        missing_required: required skills not found in resume
        missing_preferred: preferred skills not found in resume
    """
    resume_set: Set[str] = {normalize_skill(s) for s in resume_skills}
    required_set: Set[str] = {normalize_skill(s) for s in job_required_skills}
    preferred_set: Set[str] = {normalize_skill(s) for s in job_preferred_skills}

    matched: List[str] = []
    related: List[str] = []
    missing_required: List[str] = []
    missing_preferred: List[str] = []

    # Normalize map keys/values so lookups work regardless of case.
    related_map = {
        normalize_skill(key): [normalize_skill(v) for v in values]
        for key, values in (related_skill_map or {}).items()
    }

    for skill in job_required_skills:
        norm = normalize_skill(skill)
        if norm in resume_set:
            matched.append(skill)
        else:
            # Check related skills
            found_related = False
            for rel in related_map.get(norm, []):
                if rel in resume_set:
                    related.append(skill)
                    found_related = True
                    break
            if not found_related:
                missing_required.append(skill)

    for skill in job_preferred_skills:
        norm = normalize_skill(skill)
        if norm in resume_set:
            if skill not in matched:
                matched.append(skill)
        else:
            found_related = False
            for rel in related_map.get(norm, []):
                if rel in resume_set:
                    if skill not in related:
                        related.append(skill)
                    found_related = True
                    break
            if not found_related:
                missing_preferred.append(skill)

    return {
        "matched": matched,
        "related": related,
        "missing_required": missing_required,
        "missing_preferred": missing_preferred,
    }