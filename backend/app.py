import os
import sys
import json
import joblib
import numpy as np
import pandas as pd
from datetime import datetime
from io import BytesIO

from flask import Flask, request, jsonify, send_file, send_from_directory
from flask_cors import CORS

from database import init_db, save_screening, get_all_screenings

# ReportLab imports for PDF generation
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FRONTEND_DIR = os.path.join(BASE_DIR, "frontend")
MODELS_DIR = os.path.join(BASE_DIR, "ml", "models")
RESULTS_DIR = os.path.join(BASE_DIR, "ml", "results")

app = Flask(__name__, static_folder=FRONTEND_DIR)
CORS(app)

SCALER_PATH = os.path.join(MODELS_DIR, "scaler.joblib")
MODEL_PATH = os.path.join(MODELS_DIR, "best_model.joblib")
METRICS_PATH = os.path.join(RESULTS_DIR, "model_metrics.json")

FEATURE_NAMES = ['age', 'gender', 'height', 'weight', 'ap_hi', 'ap_lo', 'cholesterol', 'gluc', 'smoke', 'alco', 'active', 'bmi']

# Initialize database
init_db()

# Load Model & Scaler
loaded_scaler = None
loaded_model = None
model_info = {}

def load_ml_assets():
    global loaded_scaler, loaded_model, model_info
    if os.path.exists(SCALER_PATH) and os.path.exists(MODEL_PATH):
        loaded_scaler = joblib.load(SCALER_PATH)
        loaded_model = joblib.load(MODEL_PATH)
        print(f"[+] Loaded ML model: {type(loaded_model).__name__}")
    else:
        print("[-] ML model or scaler file missing. Please train the model first.")

    if os.path.exists(METRICS_PATH):
        with open(METRICS_PATH, "r") as f:
            model_info = json.load(f)

load_ml_assets()

# Serve Frontend SPA
@app.route("/", methods=["GET"])
def index():
    return send_from_directory(FRONTEND_DIR, "index.html")

@app.route("/<path:path>", methods=["GET"])
def static_proxy(path):
    if os.path.exists(os.path.join(FRONTEND_DIR, path)):
        return send_from_directory(FRONTEND_DIR, path)
    return send_from_directory(FRONTEND_DIR, "index.html")

# API Endpoints
@app.route("/api/health", methods=["GET"])
def health_check():
    return jsonify({
        "status": "healthy",
        "service": "SmartHeart Cardiovascular Screening API",
        "model_loaded": loaded_model is not None,
        "timestamp": datetime.now().isoformat()
    })

@app.route("/api/model-info", methods=["GET"])
def get_model_info():
    if os.path.exists(METRICS_PATH):
        with open(METRICS_PATH, "r") as f:
            data = json.load(f)
        return jsonify({"success": True, "data": data})
    else:
        return jsonify({"success": False, "error": "Model evaluation results not found. Run training script first."}), 404

@app.route("/api/predict", methods=["POST"])
def predict_cardio_risk():
    if loaded_model is None or loaded_scaler is None:
        load_ml_assets()
        if loaded_model is None:
            return jsonify({"success": False, "error": "Trained ML model is not available."}), 500

    data = request.json or {}
    
    # Input Validation
    required_fields = ['age', 'gender', 'height', 'weight', 'ap_hi', 'ap_lo', 'cholesterol', 'gluc', 'smoke', 'alco', 'active']
    missing = [f for f in required_fields if f not in data]
    if missing:
        return jsonify({"success": False, "error": f"Missing required fields: {', '.join(missing)}"}), 400

    try:
        age = float(data['age'])
        gender_raw = data['gender']
        if isinstance(gender_raw, str):
            gender_val = 1 if gender_raw.lower() in ['female', 'f', '1'] else 2
            gender_str = "Female" if gender_val == 1 else "Male"
        else:
            gender_val = int(gender_raw)
            gender_str = "Female" if gender_val == 1 else "Male"
            
        height = float(data['height'])
        weight = float(data['weight'])
        ap_hi = int(data['ap_hi'])
        ap_lo = int(data['ap_lo'])
        cholesterol = int(data['cholesterol'])
        gluc = int(data['gluc'])
        smoke = int(data['smoke'])
        alco = int(data['alco'])
        active = int(data['active'])
    except (ValueError, TypeError) as e:
        return jsonify({"success": False, "error": f"Invalid numeric input data: {str(e)}"}), 400

    if not (18 <= age <= 100):
        return jsonify({"success": False, "error": "Age must be between 18 and 100 years."}), 400
    if not (100 <= height <= 230):
        return jsonify({"success": False, "error": "Height must be between 100 cm and 230 cm."}), 400
    if not (30 <= weight <= 220):
        return jsonify({"success": False, "error": "Weight must be between 30 kg and 220 kg."}), 400
    if not (70 <= ap_hi <= 240):
        return jsonify({"success": False, "error": "Systolic Blood Pressure must be between 70 and 240 mmHg."}), 400
    if not (40 <= ap_lo <= 180):
        return jsonify({"success": False, "error": "Diastolic Blood Pressure must be between 40 and 180 mmHg."}), 400
    if ap_hi <= ap_lo:
        return jsonify({"success": False, "error": "Systolic BP (ap_hi) must be strictly higher than Diastolic BP (ap_lo)."}), 400

    bmi = round(weight / ((height / 100.0) ** 2), 2)
    
    # Feature DataFrame matching training column names
    input_df = pd.DataFrame([[age, gender_val, height, weight, ap_hi, ap_lo, cholesterol, gluc, smoke, alco, active, bmi]], columns=FEATURE_NAMES)
    scaled_vector = loaded_scaler.transform(input_df)
    prediction = loaded_model.predict(scaled_vector)[0]
    
    if hasattr(loaded_model, "predict_proba"):
        probabilities = loaded_model.predict_proba(scaled_vector)[0]
        risk_probability = float(probabilities[1])
    else:
        risk_probability = 0.85 if prediction == 1 else 0.15

    risk_percentage = round(risk_probability * 100, 1)

    if risk_percentage < 40.0:
        risk_category = "Low Cardiovascular Risk"
        risk_level = "low"
    elif risk_percentage < 65.0:
        risk_category = "Moderate Cardiovascular Risk"
        risk_level = "moderate"
    else:
        risk_category = "Elevated / High Cardiovascular Risk"
        risk_level = "high"

    chol_map = {1: "Normal", 2: "Above Normal", 3: "Well Above Normal"}
    gluc_map = {1: "Normal", 2: "Above Normal", 3: "Well Above Normal"}

    awareness_notes = []
    if ap_hi >= 130 or ap_lo >= 80:
        awareness_notes.append("Blood pressure indicates hypertension stage (≥130/80 mmHg). Regular BP monitoring and sodium reduction are advised.")
    else:
        awareness_notes.append("Blood pressure is within optimal range (<120/80 mmHg). Maintain balanced diet.")

    if cholesterol > 1:
        awareness_notes.append("Cholesterol level is elevated. Consider dietary adjustments low in saturated fats and consult a clinical professional.")

    if gluc > 1:
        awareness_notes.append("Glucose level is above normal. Regular blood glucose check-ups are recommended.")

    if bmi >= 25.0:
        awareness_notes.append(f"Derived BMI is {bmi} (Overweight/Obese category). Regular physical activity and caloric balance support cardiovascular health.")

    if smoke == 1:
        awareness_notes.append("Smoking significantly increases arterial stiffness and cardiovascular vulnerability. Cessation is strongly encouraged.")

    if active == 0:
        awareness_notes.append("Increasing daily physical activity (e.g., 150 mins/week moderate exercise) lowers cardiovascular risk factors.")

    model_name = model_info.get("best_model", "Selected ML Model")

    record_data = {
        "age": age,
        "gender": gender_str,
        "height": height,
        "weight": weight,
        "bmi": bmi,
        "ap_hi": ap_hi,
        "ap_lo": ap_lo,
        "cholesterol": chol_map.get(cholesterol, "Normal"),
        "gluc": gluc_map.get(gluc, "Normal"),
        "smoke": smoke,
        "alco": alco,
        "active": active,
        "risk_score": risk_percentage,
        "risk_category": risk_category,
        "model_used": model_name
    }
    screening_id = save_screening(record_data)

    disclaimer = (
        "This result is generated by a machine-learning model trained on public cardiovascular screening data. "
        "It is intended exclusively for awareness and screening, NOT for medical diagnosis, treatment, or clinical decisions."
    )

    response_payload = {
        "success": True,
        "screening_id": screening_id,
        "risk_score": risk_percentage,
        "risk_category": risk_category,
        "risk_level": risk_level,
        "derived_bmi": bmi,
        "assessment_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "model_used": model_name,
        "model_metrics": model_info.get("models", {}).get(model_name, {}),
        "input_summary": {
            "Age": f"{age} years",
            "Gender": gender_str,
            "Height": f"{height} cm",
            "Weight": f"{weight} kg",
            "Derived BMI": f"{bmi} kg/m²",
            "Blood Pressure": f"{ap_hi}/{ap_lo} mmHg",
            "Cholesterol": chol_map.get(cholesterol, "Normal"),
            "Glucose": gluc_map.get(gluc, "Normal"),
            "Smoking": "Yes" if smoke == 1 else "No",
            "Alcohol Intake": "Yes" if alco == 1 else "No",
            "Physical Activity": "Yes" if active == 1 else "No"
        },
        "awareness_notes": awareness_notes,
        "disclaimer": disclaimer
    }
    return jsonify(response_payload)

@app.route("/api/history", methods=["GET"])
def get_history():
    screenings = get_all_screenings()
    return jsonify({"success": True, "count": len(screenings), "screenings": screenings})

@app.route("/api/generate-report", methods=["POST"])
def generate_pdf_report():
    data = request.json or {}
    input_summary = data.get("input_summary", {})
    risk_category = data.get("risk_category", "Screening Completed")
    risk_score = data.get("risk_score", "N/A")
    model_used = data.get("model_used", "SmartHeart ML Classifier")
    assessment_date = data.get("assessment_date", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    awareness_notes = data.get("awareness_notes", [])
    disclaimer = data.get("disclaimer", "Screening tool only - not a medical diagnosis.")

    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, rightMargin=36, leftMargin=36, topMargin=36, bottomMargin=36)
    story = []
    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        'DocTitle', parent=styles['Heading1'], fontName='Helvetica-Bold', fontSize=22, textColor=colors.HexColor('#0F172A'), spaceAfter=4
    )
    subtitle_style = ParagraphStyle(
        'DocSubTitle', parent=styles['Normal'], fontName='Helvetica-Bold', fontSize=11, textColor=colors.HexColor('#0284C7'), spaceAfter=15
    )

    story.append(Paragraph("SMARTHEART", title_style))
    story.append(Paragraph("Cardiovascular Risk Screening & Awareness Report", subtitle_style))
    story.append(HRFlowable(width="100%", thickness=2, color=colors.HexColor('#0284C7'), spaceAfter=15))

    meta_data = [
        [Paragraph("<b>Assessment Date:</b>", styles['Normal']), Paragraph(str(assessment_date), styles['Normal']),
         Paragraph("<b>Screening ID:</b>", styles['Normal']), Paragraph(str(data.get("screening_id", "SH-REC")), styles['Normal'])],
        [Paragraph("<b>Selected Model:</b>", styles['Normal']), Paragraph(str(model_used), styles['Normal']),
         Paragraph("<b>Target Domain:</b>", styles['Normal']), Paragraph("Cardiovascular Risk (Kaggle)", styles['Normal'])]
    ]
    meta_table = Table(meta_data, colWidths=[120, 150, 110, 150])
    meta_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#F8FAFC')),
        ('PADDING', (0,0), (-1,-1), 6),
        ('BOX', (0,0), (-1,-1), 0.5, colors.HexColor('#CBD5E1')),
    ]))
    story.append(meta_table)
    story.append(Spacer(1, 15))

    res_bg = '#DCFCE7' if 'Low' in str(risk_category) else ('#FEF9C3' if 'Moderate' in str(risk_category) else '#FEE2E2')
    res_text_color = '#166534' if 'Low' in str(risk_category) else ('#854D0E' if 'Moderate' in str(risk_category) else '#991B1B')

    res_style = ParagraphStyle(
        'ResStyle', parent=styles['Normal'], fontName='Helvetica-Bold', fontSize=14, textColor=colors.HexColor(res_text_color), alignment=1
    )
    score_style = ParagraphStyle(
        'ScoreStyle', parent=styles['Normal'], fontName='Helvetica', fontSize=11, textColor=colors.HexColor('#334155'), alignment=1
    )

    res_data = [
        [Paragraph(f"SCREENING CATEGORY: {risk_category.upper()}", res_style)],
        [Paragraph(f"Model-Assessed Risk Probability: <b>{risk_score}%</b>", score_style)]
    ]
    res_table = Table(res_data, colWidths=[530])
    res_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor(res_bg)),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('PADDING', (0,0), (-1,-1), 10),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor(res_text_color)),
    ]))
    story.append(res_table)
    story.append(Spacer(1, 15))

    story.append(Paragraph("<b>Recorded Health Parameters</b>", styles['Heading3']))
    story.append(Spacer(1, 5))

    param_rows = [[Paragraph("<b>Parameter</b>", styles['Normal']), Paragraph("<b>Entered Value</b>", styles['Normal'])]]
    for key, val in input_summary.items():
        param_rows.append([Paragraph(str(key), styles['Normal']), Paragraph(str(val), styles['Normal'])])

    param_table = Table(param_rows, colWidths=[250, 280])
    param_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#0F172A')),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('PADDING', (0,0), (-1,-1), 5),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#E2E8F0')),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#F8FAFC')]),
    ]))
    story.append(param_table)
    story.append(Spacer(1, 15))

    if awareness_notes:
        story.append(Paragraph("<b>Personalized Health Awareness Guidance</b>", styles['Heading3']))
        story.append(Spacer(1, 5))
        for note in awareness_notes:
            story.append(Paragraph(f"• {note}", styles['Normal']))
            story.append(Spacer(1, 3))
        story.append(Spacer(1, 10))

    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#CBD5E1'), spaceAfter=10))
    disc_style = ParagraphStyle(
        'DiscStyle', parent=styles['Normal'], fontName='Helvetica-Oblique', fontSize=8.5, textColor=colors.HexColor('#64748B'), leading=11
    )
    story.append(Paragraph(f"<b>IMPORTANT DISCLAIMER:</b> {disclaimer}", disc_style))

    doc.build(story)
    buffer.seek(0)
    return send_file(buffer, as_attachment=True, download_name="SmartHeart_Risk_Assessment_Report.pdf", mimetype="application/pdf")

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    print(f"[*] Starting SmartHeart Backend API on port {port}...")
    app.run(host="0.0.0.0", port=port, debug=False)
