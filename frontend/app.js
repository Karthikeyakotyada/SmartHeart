// SmartHeart Client Application Script
const API_BASE = "http://localhost:5000/api";

let currentAssessmentData = null;

document.addEventListener("DOMContentLoaded", () => {
    initBmiCalculator();
    initFormValidation();
    initPresetButtons();
    initNavigation();
    loadModelInformation();
    loadAssessmentHistory();
});

// Navigation Smooth Scroll & Active Highlight
function initNavigation() {
    const navLinks = document.querySelectorAll(".nav-link");
    navLinks.forEach(link => {
        link.addEventListener("click", (e) => {
            navLinks.forEach(l => l.classList.remove("active"));
            link.classList.add("active");
        });
    });
}

// Live BMI Calculation Listener
function initBmiCalculator() {
    const heightInput = document.getElementById("height");
    const weightInput = document.getElementById("weight");
    const bmiValSpan = document.getElementById("bmi-value");
    const bmiCategorySpan = document.getElementById("bmi-category");

    function calculateBmi() {
        const h = parseFloat(heightInput.value);
        const w = parseFloat(weightInput.value);

        if (h >= 100 && h <= 230 && w >= 30 && w <= 220) {
            const heightM = h / 100.0;
            const bmi = (w / (heightM * heightM)).toFixed(1);
            bmiValSpan.textContent = bmi;

            let cat = "Normal Weight";
            if (bmi < 18.5) cat = "Underweight";
            else if (bmi >= 25.0 && bmi < 30.0) cat = "Overweight";
            else if (bmi >= 30.0) cat = "Obese Category";

            bmiCategorySpan.textContent = cat;
        } else {
            bmiValSpan.textContent = "--.-";
            bmiCategorySpan.textContent = "Enter height & weight";
        }
    }

    heightInput.addEventListener("input", calculateBmi);
    weightInput.addEventListener("input", calculateBmi);
}

// Faculty Demonstration Presets
function initPresetButtons() {
    const lowBtn = document.getElementById("preset-low-risk");
    const highBtn = document.getElementById("preset-high-risk");

    lowBtn.addEventListener("click", () => {
        document.getElementById("age").value = 32;
        document.getElementById("gender").value = "Female";
        document.getElementById("height").value = 165;
        document.getElementById("weight").value = 58;
        document.getElementById("ap_hi").value = 110;
        document.getElementById("ap_lo").value = 72;
        document.getElementById("cholesterol").value = "1"; // Normal
        document.getElementById("gluc").value = "1";        // Normal
        document.getElementById("smoke").value = "0";       // No
        document.getElementById("alco").value = "0";        // No
        document.getElementById("active").value = "1";      // Yes
        
        // Trigger live BMI update
        document.getElementById("height").dispatchEvent(new Event("input"));
        clearValidationErrors();
    });

    highBtn.addEventListener("click", () => {
        document.getElementById("age").value = 62;
        document.getElementById("gender").value = "Male";
        document.getElementById("height").value = 172;
        document.getElementById("weight").value = 94;
        document.getElementById("ap_hi").value = 155;
        document.getElementById("ap_lo").value = 98;
        document.getElementById("cholesterol").value = "3"; // Well Above Normal
        document.getElementById("gluc").value = "2";        // Above Normal
        document.getElementById("smoke").value = "1";       // Yes
        document.getElementById("alco").value = "1";        // Yes
        document.getElementById("active").value = "0";      // No

        // Trigger live BMI update
        document.getElementById("height").dispatchEvent(new Event("input"));
        clearValidationErrors();
    });
}

function clearValidationErrors() {
    document.querySelectorAll(".error-msg").forEach(el => el.textContent = "");
    const alertBox = document.getElementById("form-global-alert");
    alertBox.classList.add("hidden");
    alertBox.textContent = "";
}

// Form Validation & Submission
function initFormValidation() {
    const form = document.getElementById("screening-form");
    const submitBtn = document.getElementById("btn-submit");
    const spinner = document.getElementById("submit-spinner");
    const alertBox = document.getElementById("form-global-alert");

    form.addEventListener("submit", async (e) => {
        e.preventDefault();
        clearValidationErrors();

        const age = parseFloat(document.getElementById("age").value);
        const gender = document.getElementById("gender").value;
        const height = parseFloat(document.getElementById("height").value);
        const weight = parseFloat(document.getElementById("weight").value);
        const ap_hi = parseInt(document.getElementById("ap_hi").value, 10);
        const ap_lo = parseInt(document.getElementById("ap_lo").value, 10);
        const cholesterol = parseInt(document.getElementById("cholesterol").value, 10);
        const gluc = parseInt(document.getElementById("gluc").value, 10);
        const smoke = parseInt(document.getElementById("smoke").value, 10);
        const alco = parseInt(document.getElementById("alco").value, 10);
        const active = parseInt(document.getElementById("active").value, 10);

        let hasError = false;

        if (isNaN(age) || age < 18 || age > 100) {
            document.getElementById("err-age").textContent = "Enter age between 18 and 100.";
            hasError = true;
        }
        if (isNaN(height) || height < 100 || height > 230) {
            document.getElementById("err-height").textContent = "Enter height between 100 and 230 cm.";
            hasError = true;
        }
        if (isNaN(weight) || weight < 30 || weight > 220) {
            document.getElementById("err-weight").textContent = "Enter weight between 30 and 220 kg.";
            hasError = true;
        }
        if (isNaN(ap_hi) || ap_hi < 70 || ap_hi > 240) {
            document.getElementById("err-ap_hi").textContent = "Systolic BP must be 70–240 mmHg.";
            hasError = true;
        }
        if (isNaN(ap_lo) || ap_lo < 40 || ap_lo > 180) {
            document.getElementById("err-ap_lo").textContent = "Diastolic BP must be 40–180 mmHg.";
            hasError = true;
        }
        if (!isNaN(ap_hi) && !isNaN(ap_lo) && ap_hi <= ap_lo) {
            document.getElementById("err-ap_hi").textContent = "Systolic BP must be strictly greater than Diastolic BP.";
            hasError = true;
        }

        if (hasError) return;

        // UI Loading State
        submitBtn.disabled = true;
        spinner.classList.remove("hidden");

        const payload = { age, gender, height, weight, ap_hi, ap_lo, cholesterol, gluc, smoke, alco, active };

        try {
            const response = await fetch(`${API_BASE}/predict`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(payload)
            });

            const result = await response.json();
            if (!response.ok || !result.success) {
                throw new Error(result.error || "Failed to calculate screening result.");
            }

            currentAssessmentData = result;
            renderScreeningResult(result);
            loadAssessmentHistory(); // Refresh history table

        } catch (err) {
            alertBox.textContent = `Error: ${err.message}`;
            alertBox.classList.remove("hidden");
        } finally {
            submitBtn.disabled = false;
            spinner.classList.add("hidden");
        }
    });

    // PDF Download Button
    document.getElementById("btn-download-pdf").addEventListener("click", downloadPdfReport);
}

// Render Screening Result Screen
function renderScreeningResult(data) {
    const resultSection = document.getElementById("result-section");
    const badge = document.getElementById("res-badge");
    const score = document.getElementById("res-score");
    const timestamp = document.getElementById("res-timestamp");
    const gaugeFill = document.getElementById("res-gauge-fill");
    const summaryGrid = document.getElementById("res-summary-grid");
    const guidanceList = document.getElementById("res-guidance-list");
    const modelNameSpan = document.getElementById("res-model-name");
    const modelF1Span = document.getElementById("res-model-f1");

    resultSection.classList.remove("hidden");

    // Scroll smoothly to results
    resultSection.scrollIntoView({ behavior: "smooth" });

    // Badge styling
    badge.className = "result-badge";
    if (data.risk_level === "low") {
        badge.textContent = "Low Cardiovascular Risk";
        badge.classList.add("badge-low-risk");
    } else if (data.risk_level === "moderate") {
        badge.textContent = "Moderate Cardiovascular Risk";
        badge.classList.add("badge-mod-risk");
    } else {
        badge.textContent = "Elevated / High Cardiovascular Risk";
        badge.classList.add("badge-high-risk");
    }

    score.textContent = `${data.risk_score}%`;
    timestamp.textContent = `Screened on: ${data.assessment_date}`;
    gaugeFill.style.width = `${Math.min(data.risk_score, 100)}%`;

    modelNameSpan.textContent = data.model_used || "XGBoost";
    if (data.model_metrics && data.model_metrics.f1_score) {
        modelF1Span.textContent = `${(data.model_metrics.f1_score * 100).toFixed(2)}%`;
    }

    // Render Parameter Summary Grid
    summaryGrid.innerHTML = "";
    Object.entries(data.input_summary).forEach(([key, val]) => {
        const item = document.createElement("div");
        item.className = "summary-item";
        item.innerHTML = `
            <div class="summary-item-label">${key}</div>
            <div class="summary-item-val">${val}</div>
        `;
        summaryGrid.appendChild(item);
    });

    // Render Personalized Guidance
    guidanceList.innerHTML = "";
    if (data.awareness_notes && data.awareness_notes.length > 0) {
        data.awareness_notes.forEach(note => {
            const li = document.createElement("li");
            li.textContent = note;
            guidanceList.appendChild(li);
        });
    } else {
        const li = document.createElement("li");
        li.textContent = "Maintain routine wellness checkups and balanced lifestyle habits.";
        guidanceList.appendChild(li);
    }
}

// Download PDF Report via API
async function downloadPdfReport() {
    if (!currentAssessmentData) {
        alert("No assessment data available to generate report.");
        return;
    }

    try {
        const resp = await fetch(`${API_BASE}/generate-report`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(currentAssessmentData)
        });

        if (!resp.ok) throw new Error("Failed to generate PDF report from server.");

        const blob = await resp.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement("a");
        a.href = url;
        a.download = `SmartHeart_Risk_Report_${Date.now()}.pdf`;
        document.body.appendChild(a);
        a.click();
        a.remove();
        window.URL.revokeObjectURL(url);
    } catch (err) {
        alert(`Error downloading report: ${err.message}`);
    }
}

// Fetch & Display Model Performance Metrics Table
async function loadModelInformation() {
    const tbody = document.getElementById("metrics-tbody");
    try {
        const resp = await fetch(`${API_BASE}/model-info`);
        const json = await resp.json();

        if (!json.success || !json.data || !json.data.models) return;

        const bestModel = json.data.best_model;
        tbody.innerHTML = "";

        Object.entries(json.data.models).forEach(([name, m]) => {
            const tr = document.createElement("tr");
            const isBest = name === bestModel;
            if (isBest) tr.className = "best-model-row";

            tr.innerHTML = `
                <td><strong>${name}</strong> ${isBest ? '<span class="best-tag">Selected Best</span>' : ''}</td>
                <td>${(m.accuracy * 100).toFixed(2)}%</td>
                <td>${(m.precision * 100).toFixed(2)}%</td>
                <td>${(m.recall * 100).toFixed(2)}%</td>
                <td>${(m.f1_score * 100).toFixed(2)}%</td>
                <td>${isBest ? '<span style="color:#0284C7; font-weight:700;">Active Model</span>' : 'Evaluated'}</td>
            `;
            tbody.appendChild(tr);
        });

        // Update stats cards in hero section
        if (json.data.total_records_processed) {
            document.getElementById("stat-records").textContent = json.data.total_records_processed.toLocaleString();
        }
        if (bestModel) {
            document.getElementById("stat-model").textContent = bestModel;
        }
        if (json.data.models[bestModel] && json.data.models[bestModel].accuracy) {
            document.getElementById("stat-accuracy").textContent = `${(json.data.models[bestModel].accuracy * 100).toFixed(2)}%`;
        }

    } catch (err) {
        tbody.innerHTML = `<tr><td colspan="6" style="color:red;">Error loading model info: ${err.message}</td></tr>`;
    }
}

// Fetch & Display Assessment History
async function loadAssessmentHistory() {
    const tbody = document.getElementById("history-tbody");
    const refreshBtn = document.getElementById("btn-refresh-history");
    if (refreshBtn) refreshBtn.onclick = loadAssessmentHistory;

    try {
        const resp = await fetch(`${API_BASE}/history`);
        const json = await resp.json();

        if (!json.success || !json.screenings || json.screenings.length === 0) {
            tbody.innerHTML = `<tr><td colspan="7" style="text-align:center; color:#64748B;">No screening records found in database yet.</td></tr>`;
            return;
        }

        tbody.innerHTML = "";
        json.screenings.forEach(rec => {
            const tr = document.createElement("tr");
            const isHigh = rec.risk_category.includes("High");
            const isMod = rec.risk_category.includes("Moderate");
            const badgeClass = isHigh ? "badge-high-risk" : (isMod ? "badge-mod-risk" : "badge-low-risk");

            tr.innerHTML = `
                <td>#${rec.id}</td>
                <td>${rec.created_at || 'Recently'}</td>
                <td>${rec.age} yrs (${rec.gender})</td>
                <td>${rec.ap_hi}/${rec.ap_lo} mmHg</td>
                <td>${rec.bmi} kg/m²</td>
                <td><strong>${rec.risk_score}%</strong></td>
                <td><span class="result-badge ${badgeClass}" style="font-size:0.78rem; padding:0.25rem 0.65rem;">${rec.risk_category}</span></td>
            `;
            tbody.appendChild(tr);
        });

    } catch (err) {
        tbody.innerHTML = `<tr><td colspan="7" style="color:red;">Error fetching history: ${err.message}</td></tr>`;
    }
}
