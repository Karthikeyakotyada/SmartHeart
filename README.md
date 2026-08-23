# SmartHeart: Cardiovascular Risk Screening and Awareness System

**SmartHeart** is a data-driven, machine-learning-powered cardiovascular risk screening and health awareness application developed for the **Zeroth Review** (College VSP/CSP Project).

> [!IMPORTANT]
> **PURPOSE & SCOPE DISCLAIMER**
> SmartHeart is **NOT** a medical diagnosis system, an AI doctor, a treatment recommendation engine, or a replacement for a clinical physician. It provides model-based cardiovascular risk screening scores using physiological features entered by the user.

---

## 📊 Dataset Specifications

- **Dataset**: Kaggle Cardiovascular Disease Dataset
- **Total Records Processed**: 68,637 (cleaned from 70,000 raw records)
- **Target Variable**: `cardio` (0: No Cardiovascular Disease, 1: Presence of Cardiovascular Disease)

### Input Features

| Feature Column | Description | Data Type / Range |
| :--- | :--- | :--- |
| `age` | Age in years (converted from days) | Numeric (18 – 100 years) |
| `gender` | Gender | Categorical (Female / Male) |
| `height` | Body Height | Numeric (100 – 230 cm) |
| `weight` | Body Weight | Numeric (30 – 220 kg) |
| `ap_hi` | Systolic Blood Pressure | Numeric (70 – 240 mmHg) |
| `ap_lo` | Diastolic Blood Pressure | Numeric (40 – 180 mmHg) |
| `cholesterol` | Serum Cholesterol Level | Categorical (1: Normal, 2: Above Normal, 3: Well Above Normal) |
| `gluc` | Fasting Glucose Level | Categorical (1: Normal, 2: Above Normal, 3: Well Above Normal) |
| `smoke` | Tobacco Smoking Status | Binary (0: Non-smoker, 1: Active smoker) |
| `alco` | Alcohol Intake | Binary (0: No/Occasional, 1: Regular) |
| `active` | Physical Activity | Binary (0: Sedentary, 1: Physically Active) |
| `bmi` | **Derived Feature**: Body Mass Index ($kg/m^2$) | Numeric ($\text{weight} / (\text{height}/100)^2$) |

---

## 🤖 Machine Learning Pipeline & Evaluation Results

All 4 machine learning models were trained on 80% training data (54,909 records) and evaluated on 20% holdout test data (13,728 records) using a fixed `random_state=42`.

### Model Comparison Table (Real Empirical Evaluation)

| Model Name | Accuracy | Precision | Recall | F1-Score | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Logistic Regression** | 72.92% | 75.57% | 66.87% | 70.96% | Evaluated |
| **Random Forest** | 73.64% | 75.80% | 68.62% | 72.03% | Evaluated |
| **XGBoost Classifier** | **73.66%** | **75.68%** | **68.90%** | **72.13%** | ★ **Selected Best Model** |
| **Support Vector Machine (SVM)** | 72.93% | 75.50% | 67.05% | 71.02% | Evaluated |

- **Best Model**: **XGBoost Classifier** (highest F1-score of 72.13% and Accuracy of 73.66%).
- **Exported Assets**: Best trained model (`best_model.joblib`), fitted scaler (`scaler.joblib`), evaluation metrics (`model_metrics.json`), and metadata (`model_info.json`).

---

## 🛠️ Architecture Overview

```
SmartHeart Project Structure
├── ml/
│   ├── data/
│   │   └── cardio_train.csv             # Kaggle dataset (~70k records)
│   ├── src/
│   │   ├── download_dataset.py          # Auto-downloader for Kaggle dataset
│   │   ├── preprocessing.py             # Data cleaning & derived BMI calculator
│   │   ├── train_model.py               # Train & evaluate 4 ML models
│   │   └── evaluate_models.py           # Summarize evaluation results
│   ├── models/
│   │   ├── best_model.joblib            # Exported XGBoost classifier
│   │   ├── scaler.joblib                # Fitted StandardScaler
│   │   └── model_info.json              # Model metadata
│   └── results/
│       └── model_metrics.json           # JSON metrics for all 4 models
├── backend/
│   ├── app.py                           # Flask REST API & SPA Static Server
│   ├── database.py                      # SQLite database handler (smartheart.db)
│   └── smartheart.db                    # SQLite DB for Assessment History
└── frontend/
    ├── index.html                       # Responsive Web Interface
    ├── styles.css                       # Modern Healthcare Design Tokens
    └── app.js                           # Form validation, API fetch, PDF download
```

---

## 🚀 How to Run the Project

### Prerequisites
- Python 3.10+ installed.

### 1. Set Up Virtual Environment & Dependencies
```bash
python -m venv venv
# On Windows PowerShell:
.\venv\Scripts\Activate.ps1
# Install dependencies:
pip install pandas numpy scikit-learn xgboost flask flask-cors joblib reportlab requests
```

### 2. Train Machine Learning Models
```bash
python ml/src/train_model.py
```
This automatically downloads `cardio_train.csv`, cleans unrealistic data, trains Logistic Regression, Random Forest, XGBoost, and SVM, evaluates metrics, and exports the best model (`best_model.joblib`).

To view the evaluation summary table at any time:
```bash
python ml/src/evaluate_models.py
```

### 3. Start the Web Server (Backend & Frontend)
```bash
python backend/app.py
```
The server will start at:
👉 **`http://localhost:5000`**

Open `http://localhost:5000` in any browser to demonstrate the complete application flow!

---

## 💡 Key Demonstration Flow (3–5 Minute Faculty Presentation)

1. **Open SmartHeart Application**: Navigate to `http://localhost:5000`.
2. **Faculty Quick Demo Presets**: Click **"Load High Risk Sample"** or **"Load Low Risk Sample"** on the form.
3. **Derived BMI Preview**: Notice live BMI calculation as height and weight change.
4. **Form Input Validation**: Enter invalid inputs (e.g. Systolic BP < Diastolic BP) to demonstrate strict input validation.
5. **Run Assessment**: Click **"Run Model Assessment"**. The backend scales parameters using fitted `StandardScaler` and runs inference using the trained **XGBoost** classifier.
6. **Screening Result & Gauge**: Inspect the calculated risk score (%), risk level badge, parameter grid, and health recommendations.
7. **Generate PDF Report**: Click **"Download PDF Assessment Report"** to get a formatted PDF.
8. **Assessment History**: Scroll down to view the saved record in the SQLite database history table.
9. **Model Performance**: View the real accuracy/F1 table comparing all 4 models.

---

## 🔒 Privacy & Scope Boundaries

- Trained exclusively on open Kaggle research dataset.
- Does **NOT** query or store hospital EMR / clinical records.
- User data is processed locally and stored in SQLite assessment history.
