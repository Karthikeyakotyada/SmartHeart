import os
import json

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULTS_PATH = os.path.join(BASE_DIR, "results", "model_metrics.json")

def print_evaluation_summary():
    if not os.path.exists(RESULTS_PATH):
        print("[-] Results file not found. Run train_model.py first.")
        return
        
    with open(RESULTS_PATH, "r") as f:
        data = json.load(f)
        
    print("\n" + "="*75)
    print(" SMARTHEART CARDIOVASCULAR RISK MODEL EVALUATION SUMMARY ")
    print("="*75)
    print(f"Total Dataset Records Processed : {data.get('total_records_processed')}")
    print(f"Train/Test Split               : {data.get('train_samples')} / {data.get('test_samples')}")
    print(f"Selected Best Model            : {data.get('best_model')}")
    print("-" * 75)
    print(f"{'Model Name':<25} | {'Accuracy':<10} | {'Precision':<10} | {'Recall':<10} | {'F1-Score':<10}")
    print("-" * 75)
    
    for model_name, metrics in data.get("models", {}).items():
        acc = f"{metrics['accuracy']*100:.2f}%"
        prec = f"{metrics['precision']*100:.2f}%"
        rec = f"{metrics['recall']*100:.2f}%"
        f1 = f"{metrics['f1_score']*100:.2f}%"
        star = " * [BEST MODEL]" if model_name == data.get('best_model') else ""
        print(f"{model_name:<25} | {acc:<10} | {prec:<10} | {rec:<10} | {f1:<10}{star}")
        
    print("="*75 + "\n")

if __name__ == "__main__":
    print_evaluation_summary()
