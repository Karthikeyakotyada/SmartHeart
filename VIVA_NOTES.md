# SmartHeart - Viva Voce Preparation Guide (Zeroth Review)

This document contains concise, technically sound answers to expected faculty viva questions for the **SmartHeart** project presentation.

---

### 1. What problem are you solving?
**Answer**: We are addressing the lack of accessible, early-stage cardiovascular risk screening in community settings. Many individuals are unaware of how their physiological indicators (such as blood pressure, cholesterol, glucose, and lifestyle factors) combine to elevate heart disease risk before severe symptoms occur.

---

### 2. Why cardiovascular screening?
**Answer**: Cardiovascular diseases (CVDs) are the leading cause of global mortality. Early screening helps identify non-symptomatic at-risk individuals, encouraging timely lifestyle modifications and routine clinical evaluations before acute events (like heart attacks or strokes) occur.

---

### 3. Why did you choose this dataset?
**Answer**: We used the Kaggle Cardiovascular Disease Dataset (~70,000 records) because it provides a large, anonymized, and statistically balanced dataset containing standard physiological and lifestyle features (`age`, `height`, `weight`, `blood pressure`, `cholesterol`, `glucose`, `smoking`, `alcohol`, `physical activity`).

---

### 4. Why not use hospital patient records?
**Answer**: Hospital patient records contain sensitive protected health information (PHI) subject to strict legal/privacy regulations (such as HIPAA). Furthermore, hospital data often reflects acute inpatient populations rather than general community screening populations. Public research datasets provide ethical, standardized, and open data for model training.

---

### 5. What are your input features?
**Answer**: We use 12 features in total:
1. `age` (Years)
2. `gender` (Female / Male)
3. `height` (cm)
4. `weight` (kg)
5. `ap_hi` (Systolic BP in mmHg)
6. `ap_lo` (Diastolic BP in mmHg)
7. `cholesterol` (1: Normal, 2: Above Normal, 3: Well Above Normal)
8. `gluc` (Glucose: 1: Normal, 2: Above Normal, 3: Well Above Normal)
9. `smoke` (0: Non-smoker, 1: Smoker)
10. `alco` (0: No, 1: Yes)
11. `active` (0: Sedentary, 1: Active)
12. `bmi` (**Derived Feature**: Body Mass Index $= \text{weight} / (\text{height}/100)^2$)

---

### 6. What is the target variable?
**Answer**: `cardio` — a binary classification target where `0` indicates no cardiovascular disease detected in screening and `1` indicates presence of cardiovascular disease risk.

---

### 7. What preprocessing did you perform?
**Answer**:
1. **Age Conversion**: Converted raw age from days to float years ($age / 365.25$).
2. **Data Cleaning**: Removed duplicates and filtered out invalid physiological records (systolic BP outside 70–240 mmHg, diastolic BP outside 40–180 mmHg, cases where systolic BP $\le$ diastolic BP, and height/weight outliers). Cleaned dataset retained 68,637 valid records.
3. **Derived Feature Engineering**: Computed Body Mass Index ($BMI$).
4. **Standardization**: Applied `StandardScaler` fitted exclusively on the 80% training set to normalize feature magnitudes.

---

### 8. Why these four ML models?
**Answer**:
- **Logistic Regression**: Serves as a baseline linear probabilistic model.
- **Random Forest**: An ensemble bagger that captures non-linear feature interactions without overfitting.
- **XGBoost**: Gradient boosted decision tree framework optimizing loss functions with regularized trees.
- **Support Vector Machine (SVM)**: Evaluates maximum-margin decision hyperplanes in high-dimensional feature space.

---

### 9. Which model performed best?
**Answer**: **XGBoost Classifier** performed best overall, achieving an **F1-score of 72.13%** and an **Accuracy of 73.66%** on the holdout test set.

---

### 10. What metrics did you use?
**Answer**:
- **Accuracy**: $73.66\%$ (Overall correct predictions)
- **Precision**: $75.68\%$ (Ratio of true positive risk predictions out of all predicted positive cases)
- **Recall**: $68.90\%$ (Ratio of true positive risk predictions captured out of all actual positive cases)
- **F1-Score**: $72.13\%$ (Harmonic mean of Precision and Recall)

---

### 11. How does the web application communicate with the model?
**Answer**: The web application uses a RESTful architecture built with Python Flask. When a user submits the frontend HTML form, client JavaScript sends a `POST /api/predict` JSON payload. The Flask backend validates inputs, computes derived $BMI$, scales features using the fitted `StandardScaler`, passes the feature vector to the trained `XGBoost` model (`best_model.joblib`), saves the result into an SQLite database, and returns the risk score percentage and guidance notes back to the frontend.

---

### 12. What exactly does the prediction mean?
**Answer**: The prediction represents the statistical probability (0–100%) that the entered physiological parameter profile belongs to the positive cardiovascular risk category based on patterns learned from the Kaggle dataset.

---

### 13. Is this a medical diagnosis?
**Answer**: **No.** SmartHeart is strictly a preliminary screening and health awareness tool. It does not replace clinical diagnostic tests (such as ECG, blood tests, or echocardiograms) or doctor evaluations.

---

### 14. What are the limitations?
**Answer**:
1. The dataset does not include clinical biomarkers such as troponin levels, ECG waveforms, or family genetic history.
2. The model relies on cross-sectional population statistics rather than longitudinal patient history.
3. High blood pressure spikes from temporary stress may inflate short-term risk scores.

---

### 15. How does this benefit the community?
**Answer**: It offers an instant, zero-cost, privacy-friendly screening interface that educates individuals on their physiological risk factors, encourages healthy lifestyle habits (exercise, smoking cessation, BP monitoring), and prompts high-risk individuals to seek professional medical advice.

---

### 16. What will you implement next?
**Answer**:
1. Incorporate SHAP interpretability plots to show individual feature attribution.
2. Add multi-language support (Hindi/Telugu/Tamil) for rural health awareness drives.
3. Develop an offline Progressive Web App (PWA) for field health workers.
