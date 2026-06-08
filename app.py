import os
import uuid
import json
from flask import Flask, render_template, request, jsonify, send_file
from werkzeug.utils import secure_filename

from config import Config
from src.pipeline import ResumeAnalysisPipeline
from src.utils.file_utils import allowed_file


app = Flask(__name__)
app.config.from_object(Config)

os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
os.makedirs(app.config["REPORT_FOLDER"], exist_ok=True)
os.makedirs("data", exist_ok=True)

pipeline = ResumeAnalysisPipeline(Config)

LATEST_FILE = "data/latest_analysis.json"


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/dashboard")
@app.route("/dashboard/")
def dashboard():
    return render_template("dashboard.html")


@app.route("/assistant")
@app.route("/assistant/")
def assistant():
    return render_template("assistant.html")


@app.route("/favicon.ico")
def favicon():
    return app.send_static_file("images/favicon.png")


@app.route("/api/health")
def health():
    return jsonify({
        "status": "ok",
        "message": "ResumeIQ backend running"
    })


@app.route("/api/analyze", methods=["POST"])
def analyze_resume():
    if "resume" not in request.files:
        return jsonify({"error": "Resume file is required"}), 400

    resume = request.files["resume"]
    job_description = request.form.get("job_description", "").strip()

    if resume.filename == "":
        return jsonify({"error": "No selected file"}), 400

    if not job_description:
        return jsonify({"error": "Job description is required"}), 400

    if not allowed_file(resume.filename, Config.ALLOWED_EXTENSIONS):
        return jsonify({"error": "Allowed file types: PDF, DOCX, TXT"}), 400

    analysis_id = str(uuid.uuid4())
    filename = secure_filename(resume.filename)
    saved_path = os.path.join(
        Config.UPLOAD_FOLDER,
        f"{analysis_id}_{filename}"
    )

    resume.save(saved_path)

    try:
        result = pipeline.run(
            analysis_id=analysis_id,
            resume_path=saved_path,
            job_description=job_description
        )

        with open(LATEST_FILE, "w", encoding="utf-8") as f:
            json.dump(result, f, indent=4)

        return jsonify(result)

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/dashboard/latest")
@app.route("/api/dashboard/latest/")
def latest_dashboard():
    if not os.path.exists(LATEST_FILE):
        return jsonify({"error": "No resume analysis found yet"}), 404

    with open(LATEST_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)

    return jsonify(data)


@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.get_json() or {}
    question = data.get("question", "").lower().strip()

    if not os.path.exists(LATEST_FILE):
        return jsonify({"answer": "Please analyze a resume first!"})

    with open(LATEST_FILE, "r", encoding="utf-8") as f:
        context_data = json.load(f)

    # Dictionary of role-specific skills for local mode fallback
    ROLE_SKILLS = {
        "frontend": ["React", "CSS", "HTML5", "JavaScript", "Tailwind", "TypeScript"],
        "data scientist": ["Python", "Machine Learning", "Pandas", "Scikit-Learn", "Statistics"],
        "backend": ["Node.js", "Express", "SQL", "APIs", "Docker", "PostgreSQL"]
    }

    # Logic to handle specific role questions
    for role, skills in ROLE_SKILLS.items():
        if role in question:
            # Filter skills the user already has from the extraction
            user_skills = [s.lower() for s in context_data['extracted_info']['skills']]
            missing = [s for s in skills if s.lower() not in user_skills]
            
            if not missing:
                return jsonify({"answer": f"You already have a strong foundation for a {role} role!"})
            return jsonify({"answer": f"To transition into a {role} role, you should focus on learning: {', '.join(missing)}."})

    # Default fallback to the analyzed job description
    missing_from_jd = context_data['recommendations']['missing_skills']
    return jsonify({"answer": f"Based on your last analysis, you are missing: {', '.join(missing_from_jd)}."})

@app.route("/api/chat/clear", methods=["POST"])
def clear_history():
    session.pop('history', None) # Removes only the chat history
    session.modified = True
    return jsonify({"status": "success", "message": "Chat history cleared."})

@app.route("/api/report/<analysis_id>")
@app.route("/api/report/<analysis_id>/")
def download_report(analysis_id):
    report_path = os.path.join(
        Config.REPORT_FOLDER,
        f"{analysis_id}.pdf"
    )

    if not os.path.exists(report_path):
        return jsonify({"error": "Report not found"}), 404

    return send_file(report_path, as_attachment=True)


if __name__ == "__main__":
    app.run(debug=True)