"""
Quick test to verify crop recommendation gives different outputs for different inputs
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from api.crop_inference import CropRecommender

# Model paths
MODEL_DIR = os.path.join(os.path.dirname(__file__), "ML", "Models")
MODEL_PATH = os.path.join(MODEL_DIR, "crop_recommendation_lgbm_model.joblib")
SCALER_PATH = os.path.join(MODEL_DIR, "crop_scaler.joblib")
LABEL_ENCODER_PATH = os.path.join(MODEL_DIR, "crop_label_encoder.joblib")

print("="*80)
print("TESTING CROP RECOMMENDATION WITH SCALER AND LABEL ENCODER")
print("="*80)

# Initialize recommender with scaler and label encoder
recommender = CropRecommender(MODEL_PATH, SCALER_PATH, LABEL_ENCODER_PATH)

# Test case 1: Rice-friendly conditions
test1 = {
    "N": 90,
    "P": 42,
    "K": 43,
    "temperature": 20.87,
    "humidity": 82.0,
    "ph": 6.5,
    "rainfall": 202.93
}

# Test case 2: Different conditions (should give different result)
test2 = {
    "N": 20,
    "P": 40,
    "K": 30,
    "temperature": 25.0,
    "humidity": 60.0,
    "ph": 7.0,
    "rainfall": 100.0
}

# Test case 3: Another different condition
test3 = {
    "N": 100,
    "P": 50,
    "K": 50,
    "temperature": 18.0,
    "humidity": 75.0,
    "ph": 6.8,
    "rainfall": 180.0
}

print("\nTest 1: Rice-friendly conditions")
print(f"Input: {test1}")
crop1, conf1, _ = recommender.predict(test1)
print(f"Result: {crop1} (confidence: {conf1:.4f})")

print("\n" + "-"*80)

print("\nTest 2: Different conditions")
print(f"Input: {test2}")
crop2, conf2, _ = recommender.predict(test2)
print(f"Result: {crop2} (confidence: {conf2:.4f})")

print("\n" + "-"*80)

print("\nTest 3: Another different condition")
print(f"Input: {test3}")
crop3, conf3, _ = recommender.predict(test3)
print(f"Result: {crop3} (confidence: {conf3:.4f})")

print("\n" + "="*80)
print("RESULTS ANALYSIS")
print("="*80)

all_same = (crop1 == crop2 == crop3)
if all_same:
    print("❌ PROBLEM: All inputs returned the same crop!")
    print(f"   All returned: {crop1}")
    print("   This indicates the scaler is not working correctly.")
else:
    print("✓ SUCCESS: Different inputs returned different crops!")
    print(f"   Test 1: {crop1}")
    print(f"   Test 2: {crop2}")
    print(f"   Test 3: {crop3}")
    print("   The model is working correctly with scaler and label encoder.")

print("="*80)
