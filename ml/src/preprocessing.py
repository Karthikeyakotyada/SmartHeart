import os
import pandas as pd
import numpy as np

def load_raw_data(data_path):
    if not os.path.exists(data_path):
        raise FileNotFoundError(f"Dataset file not found at {data_path}")
    
    # Kaggle cardio dataset uses semicolon delimiter
    df = pd.read_csv(data_path, sep=';')
    return df

def clean_data(df):
    """
    Clean the cardiovascular dataset:
    1. Drop duplicates
    2. Convert age from days to years
    3. Filter unrealistic physiological boundaries (BP, height, weight)
    4. Compute derived BMI feature consistently
    """
    df = df.copy()
    
    # Drop duplicates
    initial_len = len(df)
    df.drop_duplicates(inplace=True)
    
    # Drop 'id' column if present
    if 'id' in df.columns:
        df.drop(columns=['id'], inplace=True)
        
    # Convert age from days to years
    if df['age'].mean() > 365:
        df['age'] = (df['age'] / 365.25).round(1)
        
    # Remove unrealistic Blood Pressure entries
    # Normal systolic: 70 - 240, Diastolic: 40 - 180, and Systolic > Diastolic
    df = df[(df['ap_hi'] >= 70) & (df['ap_hi'] <= 240)]
    df = df[(df['ap_lo'] >= 40) & (df['ap_lo'] <= 180)]
    df = df[df['ap_hi'] > df['ap_lo']]
    
    # Remove unrealistic height & weight
    df = df[(df['height'] >= 100) & (df['height'] <= 220)]
    df = df[(df['weight'] >= 30) & (df['weight'] <= 220)]
    
    # Calculate derived feature: BMI (weight / (height/100)^2)
    df['bmi'] = (df['weight'] / ((df['height'] / 100.0) ** 2)).round(2)
    
    print(f"[+] Cleaned dataset: reduced from {initial_len} to {len(df)} records.")
    return df

def prepare_features_and_target(df):
    feature_cols = [
        'age', 'gender', 'height', 'weight', 
        'ap_hi', 'ap_lo', 'cholesterol', 'gluc', 
        'smoke', 'alco', 'active', 'bmi'
    ]
    X = df[feature_cols]
    y = df['cardio']
    return X, y, feature_cols
