let scoreChart = null;
let uploadedFileURL = null;

const form = document.getElementById("analyzeForm");
const dropZone = document.getElementById("dropZone");
const resumeInput = document.getElementById("resumeInput");
const fileName = document.getElementById("fileName");
const resumePreviewPanel = document.getElementById("resumePreviewPanel");
const resumePreview = document.getElementById("resumePreview");
const openResume = document.getElementById("openResume");

if (dropZone) {
    dropZone.addEventListener("dragover", (e) => {
        e.preventDefault();
        dropZone.classList.add("dragging");
    });

    dropZone.addEventListener("dragleave", () => {
        dropZone.classList.remove("dragging");
    });

    dropZone.addEventListener("drop", (e) => {
        e.preventDefault();
        dropZone.classList.remove("dragging");

        const file = e.dataTransfer.files[0];
        if (file) {
            resumeInput.files = e.dataTransfer.files;
            handlePreview(file);
        }
    });
}

if (resumeInput) {
    resumeInput.addEventListener("change", () => {
        const file = resumeInput.files[0];
        if (file) handlePreview(file);
    });
}

function handlePreview(file) {
    fileName.innerText = file.name;

    uploadedFileURL = URL.createObjectURL(file);
    openResume.href = uploadedFileURL;

    if (file.type === "application/pdf") {
        resumePreview.src = uploadedFileURL;
        resumePreviewPanel.classList.remove("hidden");
    } else {
        resumePreviewPanel.classList.add("hidden");
    }
}

if (form) {
    form.addEventListener("submit", async (e) => {
        e.preventDefault();

        const loading = document.getElementById("aiLoading");
        const result = document.getElementById("result");

        loading.classList.remove("hidden");
        result.classList.add("hidden");

        const formData = new FormData(form);

        try {
            const response = await fetch("/api/analyze", {
                method: "POST",
                body: formData
            });

            const data = await response.json();

            if (!response.ok) {
                alert(data.error || "Analysis failed");
                return;
            }

            renderAnalysis(data);
        } catch (error) {
            alert(error.message);
        } finally {
            loading.classList.add("hidden");
        }
    });
}

function renderAnalysis(data) {
    const result = document.getElementById("result");
    result.classList.remove("hidden");

    document.getElementById("finalScore").innerText = data.score.final_score + "/100";
    document.getElementById("similarityScore").innerText = data.match.similarity_score + "%";
    document.getElementById("suitabilityLabel").innerText = data.match.suitability_label;
    document.getElementById("skillCount").innerText = data.extracted_info.skills.length;

    document.getElementById("summaryText").innerText =
        data.llm_analysis.summary || "Resume analysis completed successfully.";

    document.getElementById("reportLink").href = data.report_url;

    renderChips("skillsBox", data.extracted_info.skills);
    renderChips("missingSkillsBox", data.recommendations.missing_skills);
    renderList("recommendationsList", data.recommendations.resume_improvements);
    renderList("explainList", data.explainability.decision_factors);

    renderATS(data.score.final_score);
    renderChart(data.score);

    result.scrollIntoView({ behavior: "smooth" });
}

function renderATS(score) {
    let current = 0;
    const scoreText = document.getElementById("atsScore");
    const circle = document.getElementById("atsCircle");

    const interval = setInterval(() => {
        current++;
        const angle = (current / 100) * 360;

        scoreText.innerText = current + "%";
        circle.style.background =
            `conic-gradient(#22c55e ${angle}deg, rgba(255,255,255,0.08) 0deg)`;

        if (current >= score) clearInterval(interval);
    }, 18);
}

function renderChips(id, items) {
    const box = document.getElementById(id);
    box.innerHTML = "";

    if (!items || items.length === 0) {
        box.innerHTML = "<p class='muted'>No data found</p>";
        return;
    }

    items.forEach(item => {
        const span = document.createElement("span");
        span.className = "chip";
        span.innerText = item;
        box.appendChild(span);
    });
}

function renderList(id, items) {
    const list = document.getElementById(id);
    list.innerHTML = "";

    if (!items || items.length === 0) {
        list.innerHTML = "<li>No major issues detected</li>";
        return;
    }

    items.forEach(item => {
        const li = document.createElement("li");
        li.innerText = item;
        list.appendChild(li);
    });
}

function renderChart(score) {
    const ctx = document.getElementById("scoreChart");

    if (!ctx) return;

    if (scoreChart) scoreChart.destroy();

    scoreChart = new Chart(ctx, {
        type: "radar",
        data: {
            labels: ["Final", "Skills", "Experience", "Structure"],
            datasets: [{
                label: "Resume Score",
                data: [
                    score.final_score,
                    score.skill_score,
                    score.experience_score,
                    score.structure_score
                ],
                borderColor: "#38bdf8",
                backgroundColor: "rgba(56,189,248,0.25)",
                borderWidth: 2
            }]
        },
        options: {
            scales: {
                r: {
                    suggestedMin: 0,
                    suggestedMax: 100,
                    ticks: { color: "#cbd5e1" },
                    grid: { color: "rgba(255,255,255,0.15)" },
                    pointLabels: { color: "#f8fafc" }
                }
            },
            plugins: {
                legend: {
                    labels: { color: "#f8fafc" }
                }
            }
        }
    });
}

async function sendChat() {
    const input = document.getElementById("chatInput");
    const chatBox = document.getElementById("chatBox");

    const question = input.value.trim();
    if (!question) return;

    chatBox.innerHTML += `<div class="msg user">${question}</div>`;
    input.value = "";

    const typing = document.createElement("div");
    typing.className = "msg assistant typing";
    typing.innerHTML = `ResumeIQ is thinking <i></i><i></i><i></i>`;
    chatBox.appendChild(typing);

    chatBox.scrollTop = chatBox.scrollHeight;

    const response = await fetch("/api/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question })
    });

    const data = await response.json();

    typing.remove();

    chatBox.innerHTML += `<div class="msg assistant">${data.answer}</div>`;
    chatBox.scrollTop = chatBox.scrollHeight;
}

function startVoice() {
    const SpeechRecognition =
        window.SpeechRecognition || window.webkitSpeechRecognition;

    if (!SpeechRecognition) {
        alert("Voice input is supported best in Chrome.");
        return;
    }

    const recognition = new SpeechRecognition();
    recognition.lang = "en-US";
    recognition.interimResults = false;

    recognition.onresult = (event) => {
        document.getElementById("chatInput").value =
            event.results[0][0].transcript;
    };

    recognition.start();
}
document.addEventListener("DOMContentLoaded", () => {
    if (window.location.pathname === "/dashboard" || window.location.pathname === "/dashboard/") {
        loadDashboard();
    }
});

async function loadDashboard() {
    const emptyBox = document.getElementById("dashboardEmpty");
    const contentBox = document.getElementById("dashboardContent");

    try {
        const response = await fetch("/api/dashboard/latest");
        const data = await response.json();

        if (!response.ok) {
            emptyBox.classList.remove("hidden");
            contentBox.classList.add("hidden");
            return;
        }

        emptyBox.classList.add("hidden");
        contentBox.classList.remove("hidden");

        renderDashboard(data);

    } catch (error) {
        emptyBox.classList.remove("hidden");
        contentBox.classList.add("hidden");
    }
}

function renderDashboard(data) {
    const score = data.score || {};
    const match = data.match || {};
    const extracted = data.extracted_info || {};
    const recommendations = data.recommendations || {};
    const explainability = data.explainability || {};
    const llm = data.llm_analysis || {};

    const finalScore = score.final_score || 0;

    document.getElementById("dashFinalScore").innerText = finalScore + "/100";
    document.getElementById("dashSimilarity").innerText = (match.similarity_score || 0) + "%";
    document.getElementById("dashSuitability").innerText = match.suitability_label || score.label || "-";
    document.getElementById("dashSkillsCount").innerText = (extracted.skills || []).length;

    document.getElementById("keywordScore").innerText = (score.keyword_score || 0) + "%";
    document.getElementById("semanticScore").innerText = (score.semantic_score || 0) + "%";
    document.getElementById("experienceScore").innerText = (score.experience_score || 0) + "%";
    document.getElementById("projectScore").innerText = (score.project_score || 0) + "%";

    setBar("keywordBar", score.keyword_score || 0);
    setBar("semanticBar", score.semantic_score || 0);
    setBar("experienceBar", score.experience_score || 0);
    setBar("projectBar", score.project_score || 0);

    renderATS(finalScore);
    renderDashboardChart(score);

    renderChips("dashSkillsBox", extracted.skills || []);
    renderChips("dashMissingSkillsBox", recommendations.missing_skills || []);

    renderList("dashRecommendations", recommendations.resume_improvements || []);
    renderList("dashExplainability", explainability.decision_factors || []);

    document.getElementById("dashSummary").innerText =
        llm.summary || "Resume analysis completed successfully.";

    document.getElementById("dashReportLink").href = data.report_url;
}

function setBar(id, value) {
    const bar = document.getElementById(id);
    if (bar) {
        bar.style.width = Math.min(value, 100) + "%";
    }
}

function renderDashboardChart(score) {
    const ctx = document.getElementById("dashboardScoreChart");

    if (!ctx) return;

    new Chart(ctx, {
        type: "bar",
        data: {
            labels: ["Final", "Keyword", "Semantic", "Skills", "Experience", "Projects", "Structure"],
            datasets: [{
                label: "Score",
                data: [
                    score.final_score || 0,
                    score.keyword_score || 0,
                    score.semantic_score || 0,
                    score.skill_score || 0,
                    score.experience_score || 0,
                    score.project_score || 0,
                    score.structure_score || 0
                ],
                backgroundColor: "rgba(56,189,248,0.35)",
                borderColor: "#38bdf8",
                borderWidth: 2,
                borderRadius: 10
            }]
        },
        options: {
            scales: {
                y: {
                    min: 0,
                    max: 100,
                    ticks: { color: "#cbd5e1" },
                    grid: { color: "rgba(255,255,255,0.1)" }
                },
                x: {
                    ticks: { color: "#cbd5e1" },
                    grid: { color: "rgba(255,255,255,0.05)" }
                }
            },
            plugins: {
                legend: {
                    labels: { color: "#f8fafc" }
                }
            }
        }
    });
}
function renderTimeline(timelineData) {
    const ctx = document.getElementById('timelineChart').getContext('2d');
    new Chart(ctx, {
        type: 'bar',
        data: {
            labels: timelineData.map(item => item.label),
            datasets: [{
                label: 'Years',
                data: timelineData.map(item => [item.start, item.end]), // Floating bars
                backgroundColor: 'rgba(56, 189, 248, 0.5)',
                borderColor: '#38bdf8',
                borderWidth: 1
            }]
        },
        options: {
            indexAxis: 'y', // Makes it horizontal
            scales: {
                x: { 
                    min: 2015, // Dynamic based on data
                    ticks: { stepSize: 1, color: '#cbd5e1' } 
                }
            }
        }
    });
}
async function clearChat() {
    if (!confirm("Are you sure you want to clear the chat history?")) return;

    await fetch("/api/chat/clear", { method: "POST" });
    document.getElementById("chatBox").innerHTML = `
        <div class="msg assistant">Chat cleared. How else can I help you today?</div>
    `;
}
function exportChat() {
    const chatBox = document.getElementById("chatBox");
    const messages = chatBox.querySelectorAll(".msg");
    let content = "ResumeIQ - Career Consultation Log\n";
    content += "==================================\n\n";

    messages.forEach(msg => {
        const role = msg.classList.contains("user") ? "YOU" : "RESUMEIQ";
        content += `[${role}]: ${msg.innerText.replace("ResumeIQ is thinking", "")}\n\n`;
    });

    const blob = new Blob([content], { type: "text/plain" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `ResumeIQ_Advice_${new Date().toLocaleDateString()}.txt`;
    a.click();
    URL.revokeObjectURL(url);
}