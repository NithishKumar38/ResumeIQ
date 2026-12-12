"""Project relevance matching."""

from typing import List, Dict


class ProjectMatcher:
    def match(
        self,
        resume_projects: List[Dict],
        job_technical_requirements: List[str] | None = None,
    ) -> List[Dict]:
        """Score resume projects against job technical requirements.

        Returns a list of projects with relevance scores.
        """
        results = []
        req_keywords = [r.lower() for r in (job_technical_requirements or [])]

        for proj in resume_projects:
            score = 40  # base score for having a project
            description = proj.get("description") or ""
            technologies = proj.get("technologies") or []
            proj_text = (description + " " + " ".join(technologies)).lower()
            keyword_matches = sum(1 for k in req_keywords if k in proj_text)
            score = min(100, score + (keyword_matches * 10))
            results.append({
                "project_name": proj.get("name"),
                "relevance_score": score,
                "evidence": proj.get("description"),
            })
        return results