"""
Diagnostic script to check crop recommendation model loading
"""
import os
import sys

print("\n" + "="*70)
print("CROP RECOMMENDATION MODEL DIAGNOSTIC")
print("="*70)

# Check if model file exists
model_path = r"D:\CodeKaro\AgriTech_main\Agri-Tech-hackathon\backend\ML\Models\crop_recommendation_lgbm_model.joblib"
print(f"\n1. Checking model file...")
print(f"   Path: {model_path}")
if os.path.exists(model_path):
    print(f"   ✓ File exists")
    print(f"   Size: {os.path.getsize(model_path) / 1024:.2f} KB")
else:
    print(f"   ✗ File NOT found")
    sys.exit(1)

# Check if lightgbm is installed
print(f"\n2. Checking lightgbm installation...")
try:
    import lightgbm
    print(f"   ✓ lightgbm installed (version: {lightgbm.__version__})")
except ImportError as e:
    print(f"   ✗ lightgbm NOT installed: {e}")
    print(f"   Run: pip install lightgbm")
    sys.exit(1)

# Check if joblib is installed
print(f"\n3. Checking joblib installation...")
try:
    import joblib
    print(f"   ✓ joblib installed")
except ImportError as e:
    print(f"   ✗ joblib NOT installed: {e}")
    sys.exit(1)

# Try loading the model
print(f"\n4. Attempting to load model...")
try:
    model = joblib.load(model_path)
    print(f"   ✓ Model loaded successfully")
    print(f"   Model type: {type(model)}")
    
    # Try to get model info
    if hasattr(model, 'n_features_'):
        print(f"   Features expected: {model.n_features_}")
    if hasattr(model, 'classes_'):
        print(f"   Number of classes: {len(model.classes_)}")
        print(f"   Classes: {model.classes_[:5]}..." if len(model.classes_) > 5 else f"   Classes: {model.classes_}")
        
except Exception as e:
    print(f"   ✗ Failed to load model: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test prediction
print(f"\n5. Testing prediction...")
try:
    import numpy as np
    import pandas as pd
    
    # Sample input
    test_input = pd.DataFrame({
        'N': [90],
        'P': [42],
        'K': [43],
        'temperature': [20.87],
        'humidity': [82.0],
        'ph': [6.5],
        'rainfall': [202.93]
    })
    
    prediction = model.predict(test_input)
    print(f"   ✓ Prediction successful")
    print(f"   Predicted crop: {prediction[0]}")
    
    # Get probabilities if available
    if hasattr(model, 'predict_proba'):
        proba = model.predict_proba(test_input)
        print(f"   Confidence: {proba[0].max():.4f}")
        
except Exception as e:
    print(f"   ✗ Prediction failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n" + "="*70)
print("✓ ALL CHECKS PASSED - Model is working correctly!")
print("="*70)
print("\nThe model should work when the server restarts.")
print("Make sure to restart the server after installing lightgbm.\n")
