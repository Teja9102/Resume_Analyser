import re


DEFAULT_SKILLS = [
    "python", "java", "c++", "sql", "mysql", "mongodb", "html", "css",
    "javascript", "react", "node", "flask", "django", "fastapi",
    "machine learning", "deep learning", "data science", "data analysis",
    "nlp", "llm", "bert", "gpt", "transformers", "hugging face",
    "pandas", "numpy", "scikit-learn", "tensorflow", "keras", "pytorch",
    "xgboost", "statistics", "power bi", "tableau", "excel",
    "aws", "azure", "docker", "git", "linux", "api", "rest api",
    "database", "sqlite", "postgresql", "communication", "leadership",
    "problem solving", "teamwork", "project management"
]


import spacy
from spacy.matcher import PhraseMatcher

class ResumeExtractor:
    def __init__(self):
        # Load a medium English model for better word vectors
        self.nlp = spacy.load("en_core_web_md")
        self.matcher = PhraseMatcher(self.nlp.vocab, attr="LOWER")
        
        # We can still use your default list as a base, 
        # but now it's processed as patterns
        from src.extractor import DEFAULT_SKILLS
        patterns = [self.nlp.make_doc(text) for text in DEFAULT_SKILLS]
        self.matcher.add("SKILL", patterns)

    def extract(self, text: str) -> dict:
        doc = self.nlp(text)
        
        # 1. Extract Skills using PhraseMatcher
        matches = self.matcher(doc)
        skills = list(set([doc[start:end].text for match_id, start, end in matches]))
        
        # 2. Extract Entities (Companies, Dates, etc.) using built-in NER
        # ORG usually refers to companies/universities
        orgs = list(set([ent.text for ent in doc.ents if ent.label_ == "ORG"]))
        
        # 3. Use your existing regex for specific formats like emails/phones
        import re
        emails = re.findall(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", text)

        return {
            "skills": sorted(skills),
            "organizations": orgs[:10], # Identify potential employers/schools
            "emails": list(set(emails)),
            "word_count": len(doc)
        }

    def _extract_skills(self, lower_text):
        found = []

        for skill in self.skills:
            if re.search(r"\b" + re.escape(skill.lower()) + r"\b", lower_text):
                found.append(skill)

        return sorted(list(set(found)))

    def _extract_section_keywords(self, lower_text, keywords):
        return sorted(list(set([k for k in keywords if k in lower_text])))

    def _extract_years_experience(self, lower_text):
        patterns = [
            r"(\d+)\+?\s*years?\s*of\s*experience",
            r"experience\s*[:\-]?\s*(\d+)\+?\s*years?",
            r"(\d+)\+?\s*yrs"
        ]

        values = []
        for pattern in patterns:
            for match in re.findall(pattern, lower_text):
                try:
                    values.append(int(match))
                except ValueError:
                    pass

        return max(values) if values else 0

    def _extract_experience_items(self, text):
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        exp_lines = []

        keywords = ["experience", "intern", "developer", "engineer", "analyst", "worked", "company", "organization"]

        for line in lines:
            if any(k in line.lower() for k in keywords):
                exp_lines.append(line)

        return exp_lines[:8]

    def _extract_projects(self, text):
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        project_lines = []

        keywords = ["project", "developed", "built", "implemented", "designed", "created", "system", "model"]

        for line in lines:
            if any(k in line.lower() for k in keywords):
                project_lines.append(line)

        return project_lines[:10]