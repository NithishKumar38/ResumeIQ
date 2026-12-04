"""Structured prompts for LLM-based resume analysis.

Prompts instruct the model to produce valid JSON and to distinguish
between direct matches, related skills, transferable skills, and
missing skills. The model must not fabricate resume content.
"""

import json

ANALYSIS_PROMPT = """
You are an expert resume analyst. Analyze the resume against the job description.

RESUME:
{resume_text}

JOB DESCRIPTION:
{job_description_text}

TASK:
Evaluate how well the resume matches the job description. Distinguish between:
- DIRECT match: the resume explicitly lists the skill/experience
- RELATED skill: similar but not identical (e.g., "React" vs "Vue")
- TRANSFERABLE skill: applicable from a different domain
- MISSING: not present in the resume

Do NOT fabricate projects, experience, certifications, or achievements.
Only use information present in the resume text.

Return valid JSON with this exact structure:
{{
  "matched_skills": [
    {{"skill": "string", "match_type": "direct|related|transferable", "resume_evidence": "string", "is_required": true}}
  ],
  "missing_skills": [
    {{"skill": "string", "match_type": "missing", "resume_evidence": null, "is_required": true}}
  ],
  "related_skills": [
    {{"skill": "string", "match_type": "related", "resume_evidence": "string", "is_required": false}}
  ],
  "relevant_experience": [
    {{"job_title": "string", "company": "string", "relevance_score": 0-100, "evidence": "string"}}
  ],
  "relevant_projects": [
    {{"project_name": "string", "relevance_score": 0-100, "evidence": "string"}}
  ],
  "qualification_gaps": [
    {{"qualification": "string", "is_mandatory": true, "related_experience_exists": false, "gap_explanation": "string"}}
  ],
  "improvement_suggestions": [
    {{"current_content": "string or null", "problem_identified": "string", "suggested_improvement": "string", "reason": "string"}}
  ],
  "summary": "brief overall assessment string"
}}

Rules:
- match_type must be one of: direct, related, transferable, missing
- relevance_score must be 0-100
- is_required distinguishes required vs preferred
- Never invent resume content
- Output ONLY valid JSON, no markdown fences, no extra text
"""

SCORING_EXPLANATION_PROMPT = """
You are a scoring explainer. Given a resume, job description, and category scores,
write a brief explanation for why points were awarded or deducted in each category.

Resume: {resume_text}
Job Description: {job_description_text}
Category Scores: {category_scores}

Return valid JSON:
{{
  "technical_skills_explanation": "string",
  "experience_explanation": "string",
  "education_explanation": "string",
  "projects_explanation": "string",
  "job_responsibilities_explanation": "string",
  "certifications_explanation": "string"
}}

Output ONLY valid JSON.
"""


def get_analysis_prompt(resume_text: str, job_description_text: str) -> str:
    return ANALYSIS_PROMPT.format(
        resume_text=resume_text,
        job_description_text=job_description_text,
    )


def get_scoring_explanation_prompt(
    resume_text: str,
    job_description_text: str,
    category_scores: dict,
) -> str:
    return SCORING_EXPLANATION_PROMPT.format(
        resume_text=resume_text,
        job_description_text=job_description_text,
        category_scores=json.dumps(category_scores, indent=2),
    )