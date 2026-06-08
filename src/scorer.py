import re


class ResumeScorer:
    def clean_text(self, text):
        return re.sub(r"[^a-zA-Z0-9 ]", " ", (text or "").lower())

    def keyword_score(self, resume_text, jd_text):
        resume_words = set(self.clean_text(resume_text).split())
        jd_words = set(self.clean_text(jd_text).split())

        stop_words = {
            "with", "this", "that", "from", "have", "will", "your", "role",
            "candidate", "should", "must", "work", "team", "based", "using"
        }

        important_keywords = [
            w for w in jd_words
            if len(w) > 3 and w not in stop_words
        ]

        if not important_keywords:
            return 50

        matched = [w for w in important_keywords if w in resume_words]
        return min(round((len(matched) / len(important_keywords)) * 100, 2), 100)

    def semantic_score(self, similarity_score):
        score = float(similarity_score)

        if score >= 85:
            score += 5
        elif score >= 70:
            score += 4
        elif score >= 55:
            score += 3
        elif score >= 40:
            score += 2

        return min(round(score, 2), 100)

    def skills_score(self, extracted_info):
        skills = extracted_info.get("skills", [])

        if not skills:
            return 35

        return min(50 + len(skills) * 4, 98)

    def experience_score(self, extracted_info):
        years = extracted_info.get("estimated_years_experience", 0)
        experience_items = extracted_info.get("experience", [])

        if years > 0:
            return min(55 + years * 10, 95)

        if experience_items:
            return min(55 + len(experience_items) * 6, 85)

        return 45

    def project_score(self, extracted_info):
        projects = extracted_info.get("projects", [])

        if not projects:
            return 45

        return min(55 + len(projects) * 6, 95)

    def structure_score(self, resume_text):
        lower = (resume_text or "").lower()
        score = 45

        sections = ["education", "skills", "project", "experience", "certification"]
        for sec in sections:
            if sec in lower:
                score += 10

        if len(lower.split()) > 250:
            score += 5

        return min(score, 100)

    def score(self, extracted_info, job_description, similarity_score, resume_text=""):
        keyword = self.keyword_score(resume_text, job_description)
        semantic = self.semantic_score(similarity_score)
        skills = self.skills_score(extracted_info)
        experience = self.experience_score(extracted_info)
        projects = self.project_score(extracted_info)
        structure = self.structure_score(resume_text)

        final_score = (
            keyword * 0.25 +
            semantic * 0.35 +
            skills * 0.15 +
            experience * 0.10 +
            projects * 0.10 +
            structure * 0.05
        )

        final_score = round(final_score, 2)

        if final_score >= 85:
            label = "Excellent Match"
        elif final_score >= 70:
            label = "Strong Match"
        elif final_score >= 55:
            label = "Moderate Match"
        elif final_score >= 40:
            label = "Partial Match"
        else:
            label = "Low Match"

        return {
            "final_score": final_score,
            "keyword_score": round(keyword, 2),
            "semantic_score": round(semantic, 2),
            "skill_score": round(skills, 2),
            "experience_score": round(experience, 2),
            "project_score": round(projects, 2),
            "structure_score": round(structure, 2),
            "label": label
        }