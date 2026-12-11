"""Analysis business logic: orchestrate resume-job analysis.

Combines RAG retrieval, LLM analysis, and deterministic scoring.
"""

import logging
from typing import Dict, Any
from uuid import UUID
from sqlalchemy.orm import Session

from app.database.models import Resume, JobDescription, ResumeAnalysis
from app.rag.vector_store import VectorStore
from app.rag.retrieval import RetrievalEngine
from app.analysis.requirement_analyzer import extract_requirements
from app.analysis.semantic_matcher import SemanticMatcher
from app.analysis.skill_matcher import SkillMatcher
from app.analysis.experience_matcher import ExperienceMatcher
from app.analysis.project_matcher import ProjectMatcher
from app.analysis.education_matcher import EducationMatcher
from app.analysis.score_engine import compute_total_score, explain_scores, technical_skill_score
from app.analysis.gap_analyzer import GapAnalyzer
from app.analysis.suggestion_generator import SuggestionGenerator
from app.llm.model import invoke_llm
from app.llm.prompts import get_analysis_prompt
from app.llm.structured_output import parse_llm_json


logger = logging.getLogger("resumeiq")


class AnalysisService:
    def __init__(self, db: Session, vector_store: VectorStore | None = None):
        self.db = db
        self.vector_store = vector_store
        self.retrieval_engine = RetrievalEngine(vector_store) if vector_store else None
        self.semantic_matcher = SemanticMatcher(self.retrieval_engine) if self.retrieval_engine else None
        self.skill_matcher = SkillMatcher()
        self.experience_matcher = ExperienceMatcher()
        self.project_matcher = ProjectMatcher()
        self.education_matcher = EducationMatcher()
        self.gap_analyzer = GapAnalyzer()
        self.suggestion_generator = SuggestionGenerator()

    def _mark_stage(self, db_analysis: ResumeAnalysis | None, stage: str) -> None:
        """Persist the current analysis stage so polling can show progress."""
        logger.info("Analysis stage: %s", stage)
        if db_analysis is None:
            return
        data = dict(db_analysis.analysis_data or {})
        data["status"] = "processing"
        data["stage"] = stage
        db_analysis.analysis_data = data
        self.db.add(db_analysis)
        self.db.commit()

    def run_analysis(
        self,
        user_id: UUID,
        resume_id: UUID,
        job_id: UUID,
    ) -> ResumeAnalysis:
        """Run the full analysis pipeline and persist results."""
        resume = self.db.query(Resume).filter(Resume.id == resume_id).first()
        job = self.db.query(JobDescription).filter(JobDescription.id == job_id).first()

        if not resume:
            raise ValueError("Resume not found")
        if not job:
            raise ValueError("Job description not found")

        db_analysis = self.db.query(ResumeAnalysis).filter(
            ResumeAnalysis.resume_id == resume_id,
            ResumeAnalysis.job_id == job_id,
            ResumeAnalysis.user_id == user_id,
        ).order_by(ResumeAnalysis.created_at.desc()).first()

        # 1. RAG: store resume chunks and retrieve evidence (optional if Supabase unavailable)
        self._mark_stage(db_analysis, "storing_chunks")
        if self.vector_store:
            self.vector_store.store_chunks(
                chunks=[{
                    "chunk_content": resume.extracted_text or "",
                    "section_name": "Full Resume",
                    "document_type": "resume",
                    "metadata": {},
                }],
                document_id=resume_id,
            )

        # 2. Extract requirements from JD
        self._mark_stage(db_analysis, "extracting_requirements")
        from app.extraction.job_extractor import JobDescriptionStructured
        jd_structured = JobDescriptionStructured(**job.structured_data) if job.structured_data else JobDescriptionStructured()
        requirements = extract_requirements(jd_structured)

        # 3. Semantic matching: retrieve evidence for each requirement (optional if Supabase unavailable)
        self._mark_stage(db_analysis, "semantic_matching")
        matched_requirements = []
        if self.semantic_matcher:
            matched_requirements = self.semantic_matcher.match_requirements_to_resume(
                requirements, resume_id
            )

        # 4. Skill matching
        resume_structured = resume.structured_data or {}
        skill_result = self.skill_matcher.match(
            resume_skills=resume_structured.get("technical_skills", []),
            job_required_skills=jd_structured.required_skills,
            job_preferred_skills=jd_structured.preferred_skills,
        )

        # 5. Experience matching
        experience_results = self.experience_matcher.match(
            resume_experience=resume_structured.get("experience", []),
            job_required_experience=jd_structured.required_experience,
        )

        # 6. Project matching
        project_results = self.project_matcher.match(
            resume_projects=resume_structured.get("projects", []),
            job_technical_requirements=jd_structured.technical_tools,
        )

        # 7. Education matching
        education_result = self.education_matcher.match(
            resume_education=resume_structured.get("education", []),
            job_education_requirements=jd_structured.educational_qualifications,
        )

        # 8. LLM analysis
        self._mark_stage(db_analysis, "llm_analysis")
        analysis_prompt = get_analysis_prompt(resume.extracted_text or "", job.description)
        from app.extraction.structured_extractor import AnalysisResult
        llm_error = None
        try:
            llm_response = invoke_llm(analysis_prompt)
            analysis_result = parse_llm_json(llm_response.content, AnalysisResult)
        except Exception as exc:
            # The LLM is advisory: deterministic matching and scoring still
            # produce a usable report if the model is unavailable or returns
            # malformed output.
            logger.warning("LLM analysis failed: %s", exc, exc_info=True)
            llm_error = f"{type(exc).__name__}: {exc}"
            analysis_result = AnalysisResult(
                summary="LLM analysis unavailable; deterministic scoring used."
            )

        # 9. Deterministic scoring
        self._mark_stage(db_analysis, "scoring")
        category_scores = {
            "technical_skills": technical_skill_score(
                matched=len(skill_result["matched"]),
                related=len(skill_result["related"]),
                required_count=len(jd_structured.required_skills),
            ),
            "experience": sum(e["relevance_score"] for e in experience_results) / max(len(experience_results), 1),
            "education": education_result["score"],
            "projects": sum(p["relevance_score"] for p in project_results) / max(len(project_results), 1),
            "job_responsibilities": 70,  # placeholder based on responsibility matching
            "certifications": 50 if resume_structured.get("certifications") else 0,
        }
        scoring = compute_total_score(category_scores)
        explanations = explain_scores(category_scores, scoring["total_score"])

        # 10. Gap analysis
        gaps = self.gap_analyzer.analyze(
            missing_required=skill_result["missing_required"],
            missing_preferred=skill_result["missing_preferred"],
            related_skills=skill_result["related"],
            resume_skills=resume_structured.get("technical_skills", []),
        )

        # 11. Improvement suggestions
        suggestions = self.suggestion_generator.generate(
            matched_skills=skill_result["matched"],
            missing_skills=gaps,
            resume_text=resume.extracted_text or "",
            job_title=job.job_title,
        )

        # 12. Persist analysis results (mark as completed)
        analysis_data = {
            "llm_analysis": analysis_result.model_dump(),
            "skill_matching": skill_result,
            "experience_matching": experience_results,
            "project_matching": project_results,
            "education_matching": education_result,
            "score_explanations": explanations,
            "gaps": gaps,
            "matched_requirements": matched_requirements,
            "status": "completed",
            "stage": "completed",
        }
        if llm_error:
            analysis_data["llm_error"] = llm_error

        # Update the analysis record created as "processing" by the route
        if db_analysis:
            db_analysis.total_score = scoring["total_score"]
            db_analysis.category_scores = scoring["weighted_scores"]
            db_analysis.matched_skills = skill_result["matched"]
            db_analysis.missing_skills = skill_result["missing_required"] + skill_result["missing_preferred"]
            db_analysis.related_skills = skill_result["related"]
            db_analysis.suggestions = suggestions
            db_analysis.analysis_data = analysis_data
            self.db.add(db_analysis)
            self.db.commit()
            self.db.refresh(db_analysis)
        else:
            # Fallback: create new record
            db_analysis = ResumeAnalysis(
                user_id=user_id,
                resume_id=resume_id,
                job_id=job_id,
                total_score=scoring["total_score"],
                category_scores=scoring["weighted_scores"],
                matched_skills=skill_result["matched"],
                missing_skills=skill_result["missing_required"] + skill_result["missing_preferred"],
                related_skills=skill_result["related"],
                suggestions=suggestions,
                analysis_data=analysis_data,
            )
            self.db.add(db_analysis)
            self.db.commit()
            self.db.refresh(db_analysis)

        return db_analysis