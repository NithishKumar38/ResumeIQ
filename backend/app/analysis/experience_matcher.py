"""Experience relevance matching."""

from typing import List, Dict


class ExperienceMatcher:
    def match(
        self,
        resume_experience: List[Dict],
        job_required_experience: str | None,
    ) -> List[Dict]:
        """Score resume experience against job experience requirements.

        Returns a list of experience entries with relevance scores.
        """
        results = []
        required_years = 0
        if job_required_experience:
            import re
            match = re.search(r"(\d+)", job_required_experience)
            if match:
                required_years = int(match.group(1))

        for exp in resume_experience:
            score = 50  # base score for having experience
            if required_years > 0:
                # Simple heuristic: more experience = higher score, capped at 100
                score = min(100, score + (required_years * 5))
            results.append({
                "job_title": exp.get("title"),
                "company": exp.get("company"),
                "relevance_score": score,
                "evidence": exp.get("description"),
            })
        return results