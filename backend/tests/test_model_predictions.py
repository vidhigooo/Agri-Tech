"""
Test script to debug why predictions are stuck on index 9
This will test the model with dummy images
"""
import numpy as np
from PIL import Image
import tensorflow as tf
from tensorflow.keras.models import load_model
import json

# Load model
print("Loading model...")
model = load_model('ML/Models/plant_disease_model.keras')

# Load class names
with open('ML/Models/class_names.json', 'r') as f:
    class_names = json.load(f)

print(f"\nModel has {len(class_names)} classes")
print(f"Model output shape: {model.output_shape}")

# Create 3 different test images
test_images = [
    np.ones((224, 224, 3)) * 255,  # White image
    np.zeros((224, 224, 3)),        # Black image  
    np.random.randint(0, 255, (224, 224, 3), dtype=np.uint8)  # Random noise
]

print("\n" + "="*80)
print("TESTING MODEL PREDICTIONS")
print("="*80)

for i, img_array in enumerate(test_images):
    print(f"\n--- Test Image {i+1} ---")
    
    # Convert to PIL Image
    img = Image.fromarray(img_array.astype('uint8'))
    
    # Preprocess exactly as in inference.py
    img = img.resize((224, 224))
    img_array = np.array(img)
    img_array = tf.keras.applications.mobilenet_v2.preprocess_input(img_array)
    img_array = np.expand_dims(img_array, axis=0)
    
    print(f"Preprocessed shape: {img_array.shape}")
    print(f"Preprocessed min/max: {img_array.min():.3f} / {img_array.max():.3f}")
    
    # Predict
    predictions = model.predict(img_array, verbose=0)
    probabilities = predictions[0]
    
    # Get top 5
    top_5_indices = np.argsort(probabilities)[-5:][::-1]
    print(f"\nTop 5 predictions:")
    for idx in top_5_indices:
        print(f"  {idx}: {class_names[idx]:<50} - {probabilities[idx]:.4f}")
    
    # Check if predictions are all similar (stuck)
    max_prob = probabilities.max()
    min_prob = probabilities.min()
    print(f"\nProbability range: {min_prob:.6f} to {max_prob:.6f}")
    print(f"Standard deviation: {probabilities.std():.6f}")

print("\n" + "="*80)
print("ANALYSIS")
print("="*80)

# Check if model weights are frozen or corrupted
print("\nChecking model layers...")
for i, layer in enumerate(model.layers[:3]):
    print(f"Layer {i}: {layer.name} - trainable: {layer.trainable}")

print("\n✓ Test complete!")
