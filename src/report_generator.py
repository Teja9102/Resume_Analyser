import os
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.units import inch


class ReportGenerator:
    def __init__(self, report_folder: str):
        self.report_folder = report_folder
        os.makedirs(report_folder, exist_ok=True)

    def generate(self, analysis_id: str, result: dict) -> str:
        path = os.path.join(self.report_folder, f"{analysis_id}.pdf")

        c = canvas.Canvas(path, pagesize=A4)
        width, height = A4
        y = height - 0.8 * inch

        c.setFont("Helvetica-Bold", 16)
        c.drawString(0.8 * inch, y, "ResumeIQ - AI Resume Analysis Report")

        y -= 0.35 * inch
        c.setFont("Helvetica", 10)
        c.drawString(0.8 * inch, y, f"Analysis ID: {analysis_id}")

        sections = [
            ("Final ATS Score", str(result.get("score", {}).get("final_score", "")) + "/100"),
            ("Suitability Label", result.get("score", {}).get("label", "")),
            ("Semantic Similarity", str(result.get("match", {}).get("similarity_score", "")) + "%"),
            ("AI Summary", result.get("llm_analysis", {}).get("summary", "")),
            ("Missing Skills", ", ".join(result.get("recommendations", {}).get("missing_skills", []))),
            ("Recommendations", "; ".join(result.get("recommendations", {}).get("resume_improvements", []))),
            ("Explainability", "; ".join(result.get("explainability", {}).get("decision_factors", []))),
        ]

        y -= 0.45 * inch

        for title, content in sections:
            if y < 1.2 * inch:
                c.showPage()
                y = height - 0.8 * inch

            c.setFont("Helvetica-Bold", 12)
            c.drawString(0.8 * inch, y, title)

            y -= 0.22 * inch
            c.setFont("Helvetica", 10)

            for line in self._wrap(str(content), 95):
                if y < 1.0 * inch:
                    c.showPage()
                    y = height - 0.8 * inch

                c.drawString(0.9 * inch, y, line)
                y -= 0.18 * inch

            y -= 0.15 * inch

        c.save()
        return path

    def _wrap(self, text, width):
        words = text.split()
        lines = []
        line = ""

        for word in words:
            if len(line) + len(word) + 1 <= width:
                line += " " + word if line else word
            else:
                lines.append(line)
                line = word

        if line:
            lines.append(line)

        return lines