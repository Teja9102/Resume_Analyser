# AI-Based Resume Analyzer using LLMs for Career Guidance

Complete Flask backend for resume parsing, LLM/local analysis, semantic matching, scoring, recommendations, explainability, and PDF report generation.

## Run
```bash
python -m venv venv
venv\Scripts\activate      # Windows
# source venv/bin/activate  # Mac/Linux
pip install -r requirements.txt
copy .env.example .env
python app.py
```
Open `http://127.0.0.1:5000`.

## API
- `GET /api/health`
- `POST /api/analyze` with form-data: `resume=file`, `job_description=text`
- `GET /api/report/<analysis_id>`

## OpenAI / Local Mode
Set `USE_OPENAI=true` and add `OPENAI_API_KEY` in `.env` for OpenAI analysis. Otherwise the system runs local mode using Sentence Transformers and rule-based analysis.
