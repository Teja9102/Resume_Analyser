import json
from config import Config


class LLMAnalyzer:
    def __init__(self, config=Config):
        self.config = config
        self.client = None

        if self.config.USE_OPENAI:
            from openai import OpenAI

            if not self.config.OPENAI_API_KEY:
                raise ValueError("OPENAI_API_KEY is missing but USE_OPENAI=true")

            self.client = OpenAI(api_key=self.config.OPENAI_API_KEY)

    def analyze(self, resume_text: str, job_description: str, extracted_info: dict) -> dict:
        if self.config.USE_OPENAI:
            return self._openai_analysis(resume_text, job_description, extracted_info)

        return self._local_analysis(extracted_info)

    def _openai_analysis(self, resume_text: str, job_description: str, extracted_info: dict) -> dict:
        prompt = f"""
You are an expert AI resume analyzer and career advisor.

Analyze the resume against the job description.

Return JSON only with:
summary, strengths, weaknesses, missing_skills, career_recommendations, explanation.

Resume:
{resume_text[:6000]}

Job Description:
{job_description[:3000]}

Extracted Info:
{json.dumps(extracted_info)}
"""

        response = self.client.chat.completions.create(
            model=self.config.OPENAI_MODEL,
            messages=[
                {"role": "system", "content": "You are a strict JSON-only AI resume analyzer."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.2
        )

        content = response.choices[0].message.content

        try:
            return json.loads(content)
        except Exception:
            return {
                "summary": content,
                "strengths": [],
                "weaknesses": [],
                "missing_skills": [],
                "career_recommendations": [],
                "explanation": "LLM output could not be parsed as JSON."
            }

    def _local_analysis(self, extracted_info: dict) -> dict:
        skills = extracted_info.get("skills", [])
        projects = extracted_info.get("projects", [])
        years = extracted_info.get("estimated_years_experience", 0)

        strengths = []
        weaknesses = []

        if len(skills) >= 6:
            strengths.append("The resume contains multiple relevant technical skills.")
        else:
            weaknesses.append("The resume should include more role-specific technical skills.")

        if projects:
            strengths.append("The resume includes project-related content.")
        else:
            weaknesses.append("The resume should include practical projects with measurable outcomes.")

        if years > 0:
            strengths.append(f"The resume mentions approximately {years} year(s) of experience.")
        else:
            weaknesses.append("The resume does not clearly mention total years of experience.")

        return {
            "summary": "The resume was analyzed using local AI logic, semantic matching, skill extraction, and scoring rules.",
            "strengths": strengths,
            "weaknesses": weaknesses,
            "missing_skills": [],
            "career_recommendations": [
                "Customize the resume for each job description.",
                "Add measurable achievements and project outcomes.",
                "Include missing skills required by the target role."
            ],
            "explanation": "Local mode combines extracted resume features, embeddings, and weighted ATS scoring."
        }