"""
Model loading and inference logic for plant disease classification

This module handles:
- Loading the trained Keras model from disk (once, on startup)
- Loading class names from JSON
- Image preprocessing (exactly as used during training)
- Running inference and returning predictions
"""
import os
import json
import numpy as np
from PIL import Image
import tensorflow as tf
from tensorflow.keras.models import load_model
from typing import Tuple, Dict, List


class PlantDiseaseClassifier:
    """
    Plant Disease Image Classifier
    
    Loads a pre-trained Keras model and provides inference capabilities.
    Model is loaded once during initialization for efficiency.
    """
    
    def __init__(self, model_path: str, class_names_path: str, img_size: int = 224):
        """
        Initialize the classifier
        
        Args:
            model_path: Path to the saved Keras model (.keras file)
            class_names_path: Path to the class names JSON file
            img_size: Expected input image size (default 224 for MobileNetV2)
        """
        self.img_size = img_size
        self.model = None
        self.class_names = []
        
        # Load the model
        print(f"Loading model from: {model_path}")
        if not os.path.exists(model_path):
            raise FileNotFoundError(f"Model file not found: {model_path}")
        
        self.model = load_model(model_path)
        print(f"✓ Model loaded successfully")
        
        # Load class names
        print(f"Loading class names from: {class_names_path}")
        if not os.path.exists(class_names_path):
            raise FileNotFoundError(f"Class names file not found: {class_names_path}")
        
        with open(class_names_path, 'r') as f:
            self.class_names = json.load(f)
        
        print(f"✓ Loaded {len(self.class_names)} class names")
    
    def preprocess_image(self, image: Image.Image) -> np.ndarray:
        """
        Preprocess image exactly as required by the trained model
        
        Steps:
        1. Resize to model input size (224x224)
        2. Convert to RGB if needed
        3. Convert to array
        4. Apply MobileNetV2 preprocessing
        5. Add batch dimension
        
        Args:
            image: PIL Image object
            
        Returns:
            Preprocessed image array ready for model input
        """
        # Convert to RGB if needed (handles grayscale, RGBA, etc.)
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        # Resize to expected input size
        image = image.resize((self.img_size, self.img_size))
        
        # Convert to numpy array
        img_array = np.array(image)
        
        # Apply MobileNetV2 preprocessing (scales to [-1, 1])
        # This MUST match the preprocessing used during training
        img_array = tf.keras.applications.mobilenet_v2.preprocess_input(img_array)
        
        # Add batch dimension: (224, 224, 3) -> (1, 224, 224, 3)
        img_array = np.expand_dims(img_array, axis=0)
        
        return img_array
    
    def predict(self, image: Image.Image) -> Tuple[str, float, Dict[str, float]]:
        """
        Run inference on an image
        
        Args:
            image: PIL Image object
            
        Returns:
            Tuple of (predicted_class, confidence, all_probabilities_dict)
            - predicted_class: Name of the top predicted class
            - confidence: Confidence score (0-1) for the top prediction
            - all_probabilities_dict: Dictionary mapping all class names to probabilities
        """
        # Preprocess the image
        processed_image = self.preprocess_image(image)
        
        # Run inference
        predictions = self.model.predict(processed_image, verbose=0)
        
        # Get probabilities for all classes (predictions shape: (1, num_classes))
        probabilities = predictions[0]
        
        # Get top prediction
        predicted_class_idx = np.argmax(probabilities)
        predicted_class = self.class_names[predicted_class_idx]
        confidence = float(probabilities[predicted_class_idx])
        
        # Create dictionary of all class probabilities
        all_probabilities = {
            class_name: float(prob)
            for class_name, prob in zip(self.class_names, probabilities)
        }
        
        return predicted_class, confidence, all_probabilities
    
    def get_num_classes(self) -> int:
        """Return the number of classes the model can predict"""
        return len(self.class_names)
    
    def is_loaded(self) -> bool:
        """Check if the model is loaded and ready"""
        return self.model is not None and len(self.class_names) > 0


# Global classifier instance (loaded once when the app starts)
_classifier = None


def get_classifier() -> PlantDiseaseClassifier:
    """
    Get the global classifier instance
    
    This ensures the model is loaded only once and reused across requests.
    Call this from FastAPI startup event.
    """
    global _classifier
    if _classifier is None:
        raise RuntimeError("Classifier not initialized. Call initialize_classifier() first.")
    return _classifier


def initialize_classifier(model_path: str, class_names_path: str):
    """
    Initialize the global classifier instance
    
    Should be called once during FastAPI startup.
    
    Args:
        model_path: Path to the Keras model file
        class_names_path: Path to the class names JSON file
    """
    global _classifier
    _classifier = PlantDiseaseClassifier(model_path, class_names_path)
    print("✓ Classifier initialized and ready for inference")
