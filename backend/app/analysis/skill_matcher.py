"""Skill matching: classifies skills as matched, related, transferable, or missing."""

from typing import List, Dict
from app.extraction.skill_extractor import classify_skills


class SkillMatcher:
    def __init__(self, related_skill_map: Dict[str, List[str]] | None = None):
        # Use the built-in related-skill map so equivalents (PostgreSQL vs SQL,
        # TypeScript vs JavaScript) are not reported as hard gaps.
        from app.extraction.skill_extractor import DEFAULT_RELATED_SKILLS

        self.related_skill_map = (
            related_skill_map if related_skill_map is not None else DEFAULT_RELATED_SKILLS
        )

    def match(
        self,
        resume_skills: List[str],
        job_required_skills: List[str],
        job_preferred_skills: List[str],
    ) -> Dict[str, List[str]]:
        return classify_skills(
            resume_skills,
            job_required_skills,
            job_preferred_skills,
            self.related_skill_map,
        )