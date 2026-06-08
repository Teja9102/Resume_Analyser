class ExplainabilityEngine:
    def explain(self, match_info: dict, score_info: dict, recommendations: dict) -> dict:
        matched_skills = score_info.get("matched_skills", [])
        missing_skills = recommendations.get("missing_skills", [])

        reasons = [
            f"Semantic similarity score is {match_info.get('similarity_score', 0)}%, showing contextual alignment between resume and job description.",
            f"Keyword score is {score_info.get('keyword_score', 0)}%, based on important job description terms found in the resume.",
            f"Skill score is {score_info.get('skill_score', 0)}%, based on detected technical and soft skills.",
            f"Experience score is {score_info.get('experience_score', 0)}%, based on experience indicators found in the resume.",
            f"Project score is {score_info.get('project_score', 0)}%, based on project-related content.",
            f"Structure score is {score_info.get('structure_score', 0)}%, based on resume completeness and section quality."
        ]

        if missing_skills:
            reasons.append("Missing skills reduced the final ATS score: " + ", ".join(missing_skills[:8]))

        return {
            "decision_factors": reasons,
            "score_interpretation": self._interpret(score_info.get("final_score", 0))
        }

    def _interpret(self, score):
        if score >= 85:
            return "Excellent profile alignment. The resume is highly suitable for the job role."
        if score >= 70:
            return "Strong profile alignment. Minor improvements can further increase selection chances."
        if score >= 55:
            return "Moderate profile alignment. The resume matches the role but needs skill and keyword improvements."
        if score >= 40:
            return "Partial alignment. The resume needs stronger role-specific content."
        return "Low alignment. The resume should be significantly customized for this role."