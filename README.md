# AI Resume Analyser

This repository contains the full pipeline for an AI-powered resume analysis web application that scores resumes against job descriptions using semantic embeddings, keyword matching, NLP-based extraction, and optional LLM analysis.

The repo is organized so that a reviewer can either:

1. **Run the app locally** with a local embedding model (no API key needed); or
2. **Run with OpenAI** by setting `USE_OPENAI=true` in `.env` for richer LLM-based analysis.

For most users, use the **local mode quick start** below.

---

## What it does

Upload a resume (PDF, DOCX, or TXT) alongside a job description. The pipeline:

- Parses and cleans the resume text
- Extracts skills, experience signals, and project content using spaCy NER + PhraseMatcher
- Computes semantic similarity between resume and JD using sentence-transformers
- Scores the resume across six weighted dimensions (keyword, semantic, skills, experience, projects, structure)
- Generates recommendations and missing skill gaps
- Produces an explainability report with score breakdowns
- Optionally runs GPT-4o-mini analysis when `USE_OPENAI=true`
- Generates a downloadable PDF report
- Provides a copilot chat assistant to answer role-specific questions about the resume

---

## Project structure

```text
AI_Resume_Analyser/
├── core/
│   ├── embeddings.py        # SentenceTransformer wrapper with fallback
│   ├── extractor.py         # spaCy-based skill + entity extractor
│   ├── explainability.py    # Score breakdown and interpretation
│   ├── llm_engine.py        # OpenAI or local fallback LLM analysis
│   ├── matcher.py           # Cosine similarity matcher
│   ├── parser.py            # PDF / DOCX / TXT resume parser
│   ├── pipeline.py          # Orchestrates all stages end-to-end
│   ├── recommender.py       # Missing skills + career path suggestions
│   ├── report_generator.py  # ReportLab PDF report generator
│   ├── scorer.py            # Weighted ATS scoring engine
│   └── __init__.py
├── static/
│   ├── style.css            # Cyberpunk glassmorphism UI
│   └── script.js            # Frontend routing + chart rendering
├── templates/
│   ├── index.html           # Upload page
│   ├── dashboard.html       # Score dashboard
│   └── assistant.html       # Copilot chat page
├── data/
│   ├── uploads/             # Saved resume files (git-ignored)
│   ├── reports/             # Generated PDF reports (git-ignored)
│   └── latest_analysis.json # Most recent analysis result
├── app.py                   # Flask app + API routes
├── config.py                # Environment config
├── requirements.txt
└── .env                     # Local secrets (git-ignored)
```

---

## 1. Clone the repository

```bash
git clone https://github.com/Teja9102/AI_Resume_Analyser_.git
cd AI_Resume_Analyser_
```

---

## 2. Create a virtual environment

```bash
python3 -m venv .venv
```

Activate it:

macOS / Linux:
```bash
source .venv/bin/activate
```

Windows PowerShell:
```powershell
.\.venv\Scripts\Activate.ps1
```

---

## 3. Install dependencies

```bash
pip install -r requirements.txt
```

Then download the spaCy model used by the extractor:

```bash
python3 -m spacy download en_core_web_md
```

---

## 4. Configure environment

Create a `.env` file in the project root:

```text
# set to true to use OpenAI GPT-4o-mini for LLM analysis
USE_OPENAI=false
OPENAI_API_KEY=

# optional overrides
OPENAI_MODEL=gpt-4o-mini
LOCAL_EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
UPLOAD_FOLDER=data/uploads
REPORT_FOLDER=data/reports
MAX_CONTENT_LENGTH_MB=10
FLASK_SECRET_KEY=change_this_in_production
```

For local mode (default), leave `USE_OPENAI=false`. The app will use `sentence-transformers/all-MiniLM-L6-v2` for embeddings and rule-based local logic for LLM analysis.

---

## 5. Run the app

```bash
python3 app.py
```

Open your browser at:

```
http://127.0.0.1:5000
```

---

## 6. Usage

### Upload page (`/`)
- Upload a resume in PDF, DOCX, or TXT format
- Paste the job description into the text field
- Click **Analyse** — the pipeline runs and redirects to the dashboard

### Dashboard (`/dashboard`)
- ATS score meter (animated radial)
- Sub-score breakdown: keyword, semantic, skills, experience, projects, structure
- Extracted skills chips
- Missing skills (gaps vs. job description)
- Resume improvement recommendations
- Score explainability factors
- LLM summary
- Download PDF report button

### Copilot Assistant (`/assistant`)
- Ask role-specific questions e.g. *"What skills do I need for a data scientist role?"*
- Context is pulled from the last analysis result
- Supports voice input (Chrome recommended)
- Chat log can be exported as a `.txt` file

---

## 7. API endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/analyze` | Upload resume + JD, runs full pipeline |
| GET | `/api/dashboard/latest` | Returns latest analysis JSON |
| POST | `/api/chat` | Copilot chat query |
| POST | `/api/chat/clear` | Clear chat session |
| GET | `/api/report/<analysis_id>` | Download PDF report |
| GET | `/api/health` | Health check |

---

## 8. Scoring weights

The final ATS score is a weighted combination of six sub-scores:

| Dimension | Weight | Signal source |
|-----------|--------|---------------|
| Semantic similarity | 35% | Cosine similarity via sentence-transformers |
| Keyword coverage | 25% | JD keyword overlap with resume |
| Skills score | 15% | Matched skills from DEFAULT_SKILLS list |
| Experience score | 10% | Years of experience + experience items |
| Project score | 10% | Project-related content lines |
| Structure score | 5% | Presence of standard resume sections |

---

## 9. Running without OpenAI

The app is fully functional without an OpenAI key. In local mode:

- Embeddings use `sentence-transformers/all-MiniLM-L6-v2` (downloads on first run, ~80MB)
- LLM analysis uses rule-based logic from extracted resume features
- All scoring, recommendations, and PDF generation work identically

To switch to OpenAI mode, set in `.env`:

```text
USE_OPENAI=true
OPENAI_API_KEY=sk-...
```

---

## 10. Main outputs

After a successful analysis run:

```text
data/
├── latest_analysis.json        # Full result dict from pipeline
└── reports/<analysis_id>.pdf   # Downloadable PDF report
```

The JSON result structure:

```text
{
  "analysis_id": "...",
  "extracted_info": { skills, organizations, emails, word_count },
  "match": { similarity_score, suitability_label },
  "score": { final_score, keyword_score, semantic_score, ... label },
  "recommendations": { missing_skills, resume_improvements, career_suggestions },
  "llm_analysis": { summary, strengths, weaknesses, ... },
  "explainability": { decision_factors, score_interpretation },
  "report_url": "/api/report/<analysis_id>"
}
```

---

## Troubleshooting

### `ModuleNotFoundError: No module named 'flask'`

Make sure your virtual environment is active and dependencies are installed:

```bash
source .venv/bin/activate
pip install -r requirements.txt
```

### `pip` not found on macOS

Use the full Python module call:

```bash
python3 -m pip install -r requirements.txt
```

### spaCy model missing

```bash
python3 -m spacy download en_core_web_md
```

### SentenceTransformer not loading

The model downloads automatically on first run. If it fails due to no internet, the app falls back to a hash-based vector. For offline use, pre-download the model:

```bash
python3 -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')"
```

### Port already in use

```bash
# find what's using port 5000
lsof -i :5000
# kill it or run on a different port
python3 app.py --port 5001
```

---

## Tech stack

| Layer | Technology |
|-------|------------|
| Backend | Python 3, Flask |
| NLP / Extraction | spaCy (`en_core_web_md`), PhraseMatcher |
| Embeddings | sentence-transformers (`all-MiniLM-L6-v2`) |
| LLM (optional) | OpenAI GPT-4o-mini |
| PDF parsing | PyPDF2, python-docx |
| PDF generation | ReportLab |
| Frontend | Vanilla JS, Chart.js, CSS glassmorphism |
| Config | python-dotenv |

---

## Privacy note

Uploaded resumes are saved locally under `data/uploads/` and are not sent anywhere unless `USE_OPENAI=true`, in which case resume text (up to 6000 characters) is sent to the OpenAI API for analysis. Report PDFs are stored under `data/reports/`. Both folders are git-ignored by default.
