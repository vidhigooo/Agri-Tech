"""
Quick script to check the model's output shape and generate correct class_names.json
"""
import tensorflow as tf
from tensorflow.keras.models import load_model
import json
import os

# Load model
model_path = 'ML/Models/plant_disease_model.keras'
model = load_model(model_path)

# Get output shape
output_shape = model.output_shape
num_classes = output_shape[-1]

print(f"Model output shape: {output_shape}")
print(f"Number of classes: {num_classes}")

# Based on the notebook output, these are the correct 15 classes
# Listed in alphabetical order as the model was trained
correct_classes = sorted([
    'Pepper__bell___Bacterial_spot',
    'Pepper__bell___healthy',
    'Potato___Early_blight',
    'Potato___Late_blight',
    'Potato___healthy',
    'Tomato_Bacterial_spot',
    'Tomato_Early_blight',
    'Tomato_healthy',
    'Tomato_Late_blight',
    'Tomato_Leaf_Mold',
    'Tomato_Septoria_leaf_spot',
    'Tomato_Spider_mites_Two_spotted_spider_mite',
    'Tomato__Target_Spot',
    'Tomato__Tomato_mosaic_virus',
    'Tomato__Tomato_YellowLeaf__Curl_Virus'
])

print(f"\nActual classes from training data: {len(correct_classes)}")
print("\nClasses (alphabetical order):")
for i, cls in enumerate(correct_classes):
    print(f"{i:2d}. {cls}")

# Save correct class names
output_path = 'ML/Models/class_names.json'
with open(output_path, 'w') as f:
    json.dump(correct_classes, f, indent=2)

print(f"\n✓ Correct class_names.json saved to {output_path}")
print("\nRestart your server to use the corrected class names!")
