"""Pydantic-based structured output validation for LLM responses.

Validates and parses LLM-generated JSON into typed Python models.
"""

from pydantic import BaseModel, Field
from typing import List, Optional


class SkillMatch(BaseModel):
    skill: str
    match_type: str  # "direct", "related", "transferable", "missing"
    resume_evidence: Optional[str] = None
    is_required: bool = True


class ExperienceMatch(BaseModel):
    job_title: Optional[str] = None
    company: Optional[str] = None
    relevance_score: float = Field(ge=0, le=100)
    evidence: Optional[str] = None


class ProjectMatch(BaseModel):
    project_name: Optional[str] = None
    relevance_score: float = Field(ge=0, le=100)
    evidence: Optional[str] = None


class QualificationGap(BaseModel):
    qualification: str
    is_mandatory: bool
    related_experience_exists: bool
    gap_explanation: Optional[str] = None


class ImprovementSuggestion(BaseModel):
    current_content: Optional[str] = None
    problem_identified: str
    suggested_improvement: str
    reason: str


class AnalysisResult(BaseModel):
    matched_skills: List[SkillMatch] = Field(default_factory=list)
    missing_skills: List[SkillMatch] = Field(default_factory=list)
    related_skills: List[SkillMatch] = Field(default_factory=list)
    relevant_experience: List[ExperienceMatch] = Field(default_factory=list)
    relevant_projects: List[ProjectMatch] = Field(default_factory=list)
    qualification_gaps: List[QualificationGap] = Field(default_factory=list)
    improvement_suggestions: List[ImprovementSuggestion] = Field(default_factory=list)
    summary: Optional[str] = None