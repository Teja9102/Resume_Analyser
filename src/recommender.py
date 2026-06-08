import re
from src.extractor import DEFAULT_SKILLS


class RecommendationEngine:
    def recommend(self, extracted_info: dict, job_description: str, score_info: dict) -> dict:
        resume_skills = set(extracted_info.get("skills", []))
        jd_lower = (job_description or "").lower()

        jd_skills = set([
            skill for skill in DEFAULT_SKILLS
            if re.search(r"\b" + re.escape(skill.lower()) + r"\b", jd_lower)
        ])

        missing_skills = sorted(list(jd_skills - resume_skills))

        improvements = []

        if missing_skills:
            improvements.append("Add or improve missing job-related skills: " + ", ".join(missing_skills[:8]))

        if score_info.get("keyword_score", 0) < 50:
            improvements.append("Customize the resume with important keywords from the job description.")

        if score_info.get("experience_score", 0) < 55:
            improvements.append("Mention work experience, internships, or practical exposure more clearly.")

        if score_info.get("project_score", 0) < 55:
            improvements.append("Add strong project descriptions with tools, methods, and measurable outcomes.")

        if score_info.get("structure_score", 0) < 70:
            improvements.append("Improve resume structure by clearly adding Skills, Education, Projects, Experience, and Certifications sections.")

        improvements.append("Use measurable achievements such as accuracy, percentage improvement, time saved, or project impact.")

        return {
            "missing_skills": missing_skills,
            "resume_improvements": improvements,
            "career_suggestions": self._career_paths(resume_skills)
        }

    def _career_paths(self, skills):
        skills = set(skills)

        if {"python", "machine learning", "sql", "data science"} & skills:
            return ["Data Analyst", "Machine Learning Engineer", "Data Scientist"]

        if {"html", "css", "javascript", "react"} & skills:
            return ["Frontend Developer", "Full Stack Developer", "UI Developer"]

        if {"java", "sql", "api", "database"} & skills:
            return ["Backend Developer", "Software Engineer"]

        if {"nlp", "llm", "bert", "transformers"} & skills:
            return ["NLP Engineer", "AI Engineer", "LLM Application Developer"]

        return ["Software Developer", "Business Analyst", "Entry-Level Data Analyst"]