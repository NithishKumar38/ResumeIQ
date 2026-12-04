"""Skill gap analysis with explanations for missing skills.

For every missing skill, explains:
1. Why the skill is important
2. Whether it is mandatory or preferred
3. Whether related experience exists
4. What the candidate can do to address the gap
"""

from typing import List, Dict


class GapAnalyzer:
    def analyze(
        self,
        missing_required: List[str],
        missing_preferred: List[str],
        related_skills: List[str],
        resume_skills: List[str],
    ) -> List[Dict]:
        """Produce gap explanations for missing skills."""
        gaps = []

        for skill in missing_required:
            gaps.append({
                "skill": skill,
                "is_mandatory": True,
                "has_related_experience": skill in related_skills,
                "importance": "Required qualification for this role",
                "remediation": f"Consider gaining experience with {skill} through projects or coursework.",
            })

        for skill in missing_preferred:
            gaps.append({
                "skill": skill,
                "is_mandatory": False,
                "has_related_experience": skill in related_skills,
                "importance": "Preferred qualification; strengthens the application",
                "remediation": f"Optional: learning {skill} could improve your match.",
            })

        return gaps