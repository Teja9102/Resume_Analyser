from src.parser import ResumeParser
from src.utils.text_utils import clean_text
from src.extractor import ResumeExtractor
from src.llm_engine import LLMAnalyzer
from src.embeddings import EmbeddingEngine
from src.matcher import ResumeJobMatcher
from src.scorer import ResumeScorer
from src.recommender import RecommendationEngine
from src.explainability import ExplainabilityEngine
from src.report_generator import ReportGenerator


class ResumeAnalysisPipeline:
    def __init__(self, config):
        self.config = config

        self.parser = ResumeParser()
        self.extractor = ResumeExtractor()
        self.llm = LLMAnalyzer(config)

        self.embedding_engine = EmbeddingEngine(config)
        self.matcher = ResumeJobMatcher(self.embedding_engine)

        self.scorer = ResumeScorer()
        self.recommender = RecommendationEngine()
        self.explainability = ExplainabilityEngine()
        self.reporter = ReportGenerator(config.REPORT_FOLDER)

    def run(self, analysis_id: str, resume_path: str, job_description: str) -> dict:
        raw_resume_text = self.parser.parse(resume_path)
        resume_text = clean_text(raw_resume_text)
        jd_text = clean_text(job_description)

        extracted_info = self.extractor.extract(resume_text)

        llm_analysis = self.llm.analyze(
            resume_text=resume_text,
            job_description=jd_text,
            extracted_info=extracted_info
        )

        match_info = self.matcher.match(
            resume_text=resume_text,
            job_description=jd_text
        )

        score_info = self.scorer.score(
            extracted_info=extracted_info,
            job_description=jd_text,
            similarity_score=match_info["similarity_score"],
            resume_text=resume_text
        )

        match_info["suitability_label"] = score_info["label"]

        recommendations = self.recommender.recommend(
            extracted_info=extracted_info,
            job_description=jd_text,
            score_info=score_info
        )

        explainability = self.explainability.explain(
            match_info=match_info,
            score_info=score_info,
            recommendations=recommendations
        )

        result = {
            "analysis_id": analysis_id,
            "extracted_info": extracted_info,
            "match": match_info,
            "score": score_info,
            "recommendations": recommendations,
            "llm_analysis": llm_analysis,
            "explainability": explainability,
            "report_url": f"/api/report/{analysis_id}"
        }

        report_path = self.reporter.generate(analysis_id, result)
        result["report_path"] = report_path

        return result