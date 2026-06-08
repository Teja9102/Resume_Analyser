class ResumeJobMatcher:
    def __init__(self, embedding_engine):
        self.embedding_engine = embedding_engine

    def match(self, resume_text: str, job_description: str) -> dict:
        similarity_score = self.embedding_engine.similarity(resume_text, job_description)

        if similarity_score >= 85:
            label = "Excellent Match"
        elif similarity_score >= 70:
            label = "Strong Match"
        elif similarity_score >= 55:
            label = "Moderate Match"
        elif similarity_score >= 40:
            label = "Partial Match"
        else:
            label = "Low Match"

        return {
            "similarity_score": similarity_score,
            "suitability_label": label
        }