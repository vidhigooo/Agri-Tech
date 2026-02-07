"""
Debug script to check what the model is actually outputting
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import joblib
import pandas as pd
import numpy as np

# Model paths
MODEL_DIR = os.path.join(os.path.dirname(__file__), "ML", "Models")
MODEL_PATH = os.path.join(MODEL_DIR, "crop_recommendation_lgbm_model.joblib")
SCALER_PATH = os.path.join(MODEL_DIR, "crop_scaler.joblib")
LABEL_ENCODER_PATH = os.path.join(MODEL_DIR, "crop_label_encoder.joblib")

print("="*80)
print("DEBUG: Checking Model Output")
print("="*80)

# Load components
model = joblib.load(MODEL_PATH)
scaler = joblib.load(SCALER_PATH)
label_encoder = joblib.load(LABEL_ENCODER_PATH)

print(f"\nModel type: {type(model)}")
print(f"Model classes type: {type(model.classes_)}")
print(f"First few classes: {model.classes_[:5]}")
print(f"Are classes numeric? {isinstance(model.classes_[0], (int, np.integer))}")

print(f"\nLabel encoder classes: {label_encoder.classes_[:5]}")

# Test prediction
FEATURE_NAMES = ['N', 'P', 'K', 'temperature', 'humidity', 'ph', 'rainfall']

test_data = {
    "N": 90,
    "P": 42,
    "K": 43,
    "temperature": 20.87,
    "humidity": 82.0,
    "ph": 6.5,
    "rainfall": 202.93
}

# Create DataFrame
feature_values = [test_data[name] for name in FEATURE_NAMES]
df = pd.DataFrame([feature_values], columns=FEATURE_NAMES)

print(f"\nOriginal features:\n{df}")

# Scale
df_scaled = pd.DataFrame(scaler.transform(df), columns=FEATURE_NAMES)
print(f"\nScaled features:\n{df_scaled}")

# Predict
prediction = model.predict(df_scaled)
print(f"\nRaw prediction: {prediction}")
print(f"Prediction type: {type(prediction[0])}")
print(f"Prediction value: {prediction[0]}")

# Get probabilities
probabilities = model.predict_proba(df_scaled)[0]
classes = model.classes_

print(f"\nTop 5 predictions:")
top_indices = np.argsort(probabilities)[-5:][::-1]
for idx in top_indices:
    print(f"  Class {classes[idx]}: {probabilities[idx]:.4f}")

# Try to decode
if isinstance(prediction[0], (int, np.integer)):
    print(f"\n✓ Prediction is numeric (encoded)")
    decoded = label_encoder.inverse_transform([prediction[0]])[0]
    print(f"  Decoded: {decoded}")
else:
    print(f"\n✓ Prediction is already a string: {prediction[0]}")

print("\n" + "="*80)
