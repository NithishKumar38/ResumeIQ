"""Resume improvement suggestion generator.

Generates actionable suggestions based on gap analysis and matching results.
Never fabricates projects, experience, certifications, or achievements.
"""

from typing import List, Dict


class SuggestionGenerator:
    def generate(
        self,
        matched_skills: List[str],
        missing_skills: List[Dict],
        resume_text: str,
        job_title: str | None = None,
    ) -> List[Dict]:
        """Generate improvement suggestions.

        Returns a list of suggestions with:
        - current_content
        - problem_identified
        - suggested_improvement
        - reason
        """
        suggestions = []

        # Missing skills suggestion
        if missing_skills:
            missing_names = [m["skill"] for m in missing_skills if m.get("is_mandatory")]
            if missing_names:
                suggestions.append({
                    "current_content": None,
                    "problem_identified": f"Missing required skills: {', '.join(missing_names)}",
                    "suggested_improvement": f"Add evidence of {', '.join(missing_names)} if you possess them, or highlight transferable experience.",
                    "reason": "These are required qualifications that employers will look for.",
                })

        # Skills highlighting
        if matched_skills:
            suggestions.append({
                "current_content": None,
                "problem_identified": "Technical skills may not be prominent enough in the resume.",
                "suggested_improvement": "Create a dedicated 'Technical Skills' section near the top of your resume listing: " + ", ".join(matched_skills[:10]),
                "reason": "Recruiters and ATS scan for skills early in the document.",
            })

        # Measurable achievements
        suggestions.append({
            "current_content": None,
            "problem_identified": "Resume may lack measurable achievements.",
            "suggested_improvement": "Add quantified results (e.g., 'improved performance by 20%', 'managed 5 projects') where supported by your actual experience.",
            "reason": "Measurable achievements demonstrate impact more effectively than responsibilities alone.",
        })

        # Section ordering
        suggestions.append({
            "current_content": None,
            "problem_identified": "Section ordering may not prioritize the most relevant content.",
            "suggested_improvement": "Place your most relevant skills and experience first, tailored to this specific job description.",
            "reason": "Recruiters spend seconds on initial resume scans; lead with your strongest matches.",
        })

        return suggestions