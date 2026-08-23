import os
import json
import joblib
import numpy as np
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import LinearSVC
from sklearn.calibration import CalibratedClassifierCV
from xgboost import XGBClassifier

from preprocessing import load_raw_data, clean_data, prepare_features_and_target
from download_dataset import download_dataset

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(BASE_DIR, "data", "cardio_train.csv")
MODELS_DIR = os.path.join(BASE_DIR, "models")
RESULTS_DIR = os.path.join(BASE_DIR, "results")

def train_and_evaluate_pipeline():
    os.makedirs(MODELS_DIR, exist_ok=True)
    os.makedirs(RESULTS_DIR, exist_ok=True)
    
    # 1. Download dataset if not present
    data_file = download_dataset()
    
    # 2. Load dataset
    print("[*] Loading raw data...", flush=True)
    df_raw = load_raw_data(data_file)
    print(f"[+] Raw data loaded: {df_raw.shape[0]} records, {df_raw.shape[1]} columns", flush=True)
    
    # 3. Clean dataset
    print("[*] Cleaning invalid records and computing derived features...", flush=True)
    df_clean = clean_data(df_raw)
    
    # 4. Features and target split
    X, y, feature_names = prepare_features_and_target(df_clean)
    print(f"[+] Features ({len(feature_names)}): {feature_names}", flush=True)
    
    # 5. Train/Test split (80/20, reproducible random state 42)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    print(f"[+] Data split: {X_train.shape[0]} train samples, {X_test.shape[0]} test samples.", flush=True)
    
    # 6. Fit StandardScaler on training data
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    # Save Scaler
    scaler_path = os.path.join(MODELS_DIR, "scaler.joblib")
    joblib.dump(scaler, scaler_path)
    print(f"[+] Fitted Scaler saved to {scaler_path}", flush=True)
    
    # 7. Define 4 distinct models
    models = {
        "Logistic Regression": LogisticRegression(random_state=42, max_iter=1000),
        "Random Forest": RandomForestClassifier(n_estimators=150, max_depth=12, random_state=42, n_jobs=-1),
        "XGBoost": XGBClassifier(n_estimators=150, max_depth=6, learning_rate=0.08, random_state=42, eval_metric='logloss'),
        "SVM": CalibratedClassifierCV(LinearSVC(random_state=42, max_iter=2500, dual=False), cv=3)
    }
    
    evaluation_results = {}
    best_model = None
    best_model_name = ""
    best_f1 = -1.0
    trained_model_objects = {}
    
    print("\n" + "="*60, flush=True)
    print(" TRAINING & EVALUATING ML MODELS ", flush=True)
    print("="*60, flush=True)
    
    for name, model in models.items():
        print(f"\n[*] Training {name}...", flush=True)
        model.fit(X_train_scaled, y_train)
        
        y_pred = model.predict(X_test_scaled)
        
        acc = float(accuracy_score(y_test, y_pred))
        prec = float(precision_score(y_test, y_pred, zero_division=0))
        rec = float(recall_score(y_test, y_pred, zero_division=0))
        f1 = float(f1_score(y_test, y_pred, zero_division=0))
        cm = confusion_matrix(y_test, y_pred).tolist()
        
        metrics = {
            "accuracy": round(acc, 4),
            "precision": round(prec, 4),
            "recall": round(rec, 4),
            "f1_score": round(f1, 4),
            "confusion_matrix": cm
        }
        
        evaluation_results[name] = metrics
        trained_model_objects[name] = model
        
        print(f"    - Accuracy : {acc*100:.2f}%", flush=True)
        print(f"    - Precision: {prec*100:.2f}%", flush=True)
        print(f"    - Recall   : {rec*100:.2f}%", flush=True)
        print(f"    - F1-Score : {f1*100:.2f}%", flush=True)
        
        # Select best model based on F1-score (or Accuracy)
        if f1 > best_f1:
            best_f1 = f1
            best_model_name = name
            best_model = model
            
    print("\n" + "="*60, flush=True)
    print(f"[+] BEST MODEL SELECTED: {best_model_name} (F1-score: {best_f1*100:.2f}%)", flush=True)
    print("="*60, flush=True)
    
    # 8. Save evaluation metrics to JSON
    metrics_json_path = os.path.join(RESULTS_DIR, "model_metrics.json")
    results_payload = {
        "best_model": best_model_name,
        "feature_names": feature_names,
        "total_records_processed": int(len(df_clean)),
        "train_samples": int(X_train.shape[0]),
        "test_samples": int(X_test.shape[0]),
        "models": evaluation_results
    }
    with open(metrics_json_path, "w") as f:
        json.dump(results_payload, f, indent=4)
    print(f"[+] Evaluation metrics saved to {metrics_json_path}", flush=True)
    
    # 9. Save best trained model object
    best_model_path = os.path.join(MODELS_DIR, "best_model.joblib")
    joblib.dump(best_model, best_model_path)
    print(f"[+] Trained best model saved to {best_model_path}", flush=True)
    
    # Save model info metadata
    model_info_path = os.path.join(MODELS_DIR, "model_info.json")
    with open(model_info_path, "w") as f:
        json.dump({
            "selected_model": best_model_name,
            "metrics": evaluation_results[best_model_name],
            "feature_names": feature_names,
            "models": evaluation_results
        }, f, indent=4)
    print(f"[+] Model metadata saved to {model_info_path}", flush=True)
        
    return results_payload

if __name__ == "__main__":
    train_and_evaluate_pipeline()
