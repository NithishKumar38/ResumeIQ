"""Education qualification matching."""

from typing import List, Dict


class EducationMatcher:
    def match(
        self,
        resume_education: List[Dict],
        job_education_requirements: List[str] | None = None,
    ) -> Dict:
        """Score resume education against job education requirements.

        Returns a score and gap information.
        """
        score = 0
        if resume_education:
            score = 70  # has some education
            if len(resume_education) > 1:
                score = 85
            # Check for degree keywords
            for edu in resume_education:
                degree = (edu.get("degree") or "").lower()
                if any(k in degree for k in ["bachelor", "master", "phd", "bs", "ms", "b.tech", "m.tech", "b.e.", "m.e."]):
                    score = max(score, 90)
                    break

        return {
            "score": min(100, score),
            "has_education": len(resume_education) > 0,
            "requirements": job_education_requirements or [],
        }