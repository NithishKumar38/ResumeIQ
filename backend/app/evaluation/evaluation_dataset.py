"""Gold-standard evaluation dataset for testing analysis accuracy."""

TEST_CASES = [
    {
        "resume_text": "Software Engineer with 5 years of Python, React, AWS experience. Built microservices using Django and PostgreSQL.",
        "job_description": "Looking for a Python developer with React and AWS experience. Must have 3+ years experience.",
        "expected_score_range": (70, 95),
        "expected_matched_skills": ["python", "react", "aws"],
    },
    {
        "resume_text": "Frontend developer with HTML, CSS, JavaScript. Built responsive websites.",
        "job_description": "Backend engineer needed with Java, Spring Boot, and SQL database experience.",
        "expected_score_range": (0, 40),
        "expected_matched_skills": [],
    },
]