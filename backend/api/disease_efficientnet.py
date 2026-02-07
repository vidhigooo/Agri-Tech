"""
EfficientNetB3 Plant Disease Classifier Service

This module handles:
- Loading the trained EfficientNetB3 model from the Notebooks directory
- Image preprocessing for EfficientNetB3
- Running inference and returning predictions
- Disease class names management
"""
import os
import json
import numpy as np
from PIL import Image
import tensorflow as tf
from tensorflow.keras.models import load_model
from typing import Tuple, Dict, List, Optional


# Path to models in Notebooks directory
# Get the backend directory first, then go to ML/Notebooks
BACKEND_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NOTEBOOKS_DIR = os.path.join(BACKEND_DIR, 'ML', 'Notebooks')
MODEL_PATH = os.path.join(NOTEBOOKS_DIR, 'efficientnetb3-Plant Village Disease-99.30.h5')

# EfficientNetB3 uses 224x224 images (as per training notebook)
IMG_SIZE = 224


class EfficientNetB3DiseaseClassifier:
    """
    Plant Disease Image Classifier using EfficientNetB3
    
    Uses the high-accuracy EfficientNetB3 model trained on Plant Village dataset
    Achieves 99.30% accuracy
    """
    
    def __init__(self):
        """Initialize the EfficientNetB3 classifier"""
        self.img_size = IMG_SIZE
        self.model = None
        self.class_names = []
        self._load_model()
        self._load_class_names()
    
    def _load_model(self):
        """Load the EfficientNetB3 model"""
        print(f"Loading EfficientNetB3 model from: {MODEL_PATH}")
        
        if not os.path.exists(MODEL_PATH):
            raise FileNotFoundError(
                f"Model file not found: {MODEL_PATH}\n"
                f"Please ensure 'efficientnetb3-Plant Village Disease-99.30.h5' "
                f"exists in {NOTEBOOKS_DIR}"
            )
        
        try:
            self.model = load_model(MODEL_PATH)
            print(f"✓ EfficientNetB3 model loaded successfully (99.30% accuracy)")
        except Exception as e:
            print(f"ERROR loading EfficientNetB3 model: {e}")
            raise
    
    def _load_class_names(self):
        """
        Load or generate class names for Plant Village dataset
        
        The model uses a balanced subset of Plant Village dataset with 15 disease classes
        These are the exact classes from the training notebook
        """
        # Plant Village disease classes (15 classes from balanced dataset)
        self.class_names = [
            "Tomato__Tomato_YellowLeaf__Curl_Virus",
            "Tomato_Spider_mites_Two_spotted_spider_mite",
            "Tomato__Tomato_mosaic_virus",
            "Tomato__Target_Spot",
            "Tomato_Leaf_Mold",
            "Tomato_Late_blight",
            "Tomato_Septoria_leaf_spot",
            "Tomato_healthy",
            "Tomato_Early_blight",
            "Tomato_Bacterial_spot",
            "Potato___Late_blight",
            "Potato___healthy",
            "Potato___Early_blight",
            "Pepper__bell___Bacterial_spot",
            "Pepper__bell___healthy"
        ]
        
        print(f"✓ Loaded {len(self.class_names)} disease classes")
    
    def preprocess_image(self, image: Image.Image) -> np.ndarray:
        """
        Preprocess image for EfficientNetB3
        
        EfficientNetB3 expects:
        - 224x224 RGB images (as per training notebook)
        - Pixel values scaled to [0, 1]
        
        Args:
            image: PIL Image object
            
        Returns:
            Preprocessed image array ready for model input
        """
        # Convert to RGB if needed
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        # Resize to EfficientNetB3 input size (224x224)
        image = image.resize((self.img_size, self.img_size))
        
        # Convert to numpy array
        img_array = np.array(image, dtype=np.float32)
        
        # Scale to [0, 1] (EfficientNet preprocessing)
        img_array = img_array / 255.0
        
        # Add batch dimension: (224, 224, 3) -> (1, 224, 224, 3)
        img_array = np.expand_dims(img_array, axis=0)
        
        return img_array
    
    def predict(self, image: Image.Image, top_k: int = 5) -> Tuple[str, float, Dict[str, float]]:
        """
        Run inference on an image
        
        Args:
            image: PIL Image object
            top_k: Number of top predictions to return
            
        Returns:
            Tuple containing:
                - predicted_class: Top predicted disease class name
                - confidence: Confidence score (0-1) for top prediction
                - all_predictions: Dictionary of {class_name: confidence} for top K predictions
        """
        if self.model is None:
            raise RuntimeError("Model not loaded. Call _load_model() first.")
        
        # Preprocess image
        img_array = self.preprocess_image(image)
        
        # Run inference
        predictions = self.model.predict(img_array, verbose=0)
        
        # Get prediction probabilities (softmax output)
        probabilities = predictions[0]
        
        # Get top K predictions
        top_k_indices = np.argsort(probabilities)[-top_k:][::-1]
        
        # Build results
        predicted_class = self.class_names[top_k_indices[0]]
        confidence = float(probabilities[top_k_indices[0]])
        
        all_predictions = {
            self.class_names[idx]: float(probabilities[idx])
            for idx in top_k_indices
        }
        
        return predicted_class, confidence, all_predictions
    
    def predict_with_details(self, image: Image.Image) -> Dict:
        """
        Run inference and return detailed results with disease information
        
        Args:
            image: PIL Image object
            
        Returns:
            Dictionary with prediction details including crop, disease, and recommendations
        """
        predicted_class, confidence, all_predictions = self.predict(image)
        
        # Parse the class name to extract crop and disease
        # Format: "Crop_Disease" or "Crop__Disease" or "Crop__bell___Disease"
        # Handle special cases like "Pepper__bell___Bacterial_spot"
        
        if "Pepper__bell" in predicted_class:
            crop = "Pepper (Bell)"
            disease = predicted_class.split("___")[1].replace("_", " ")
        elif "___" in predicted_class:
            parts = predicted_class.split("___")
            crop = parts[0].replace("_", " ")
            disease = parts[1].replace("_", " ")
        elif "__" in predicted_class:
            parts = predicted_class.split("__")
            crop = parts[0].replace("_", " ")
            disease = parts[1].replace("_", " ")
        else:
            # Fallback: split by single underscore
            parts = predicted_class.split("_", 1)
            crop = parts[0] if len(parts) > 0 else "Unknown"
            disease = parts[1].replace("_", " ") if len(parts) > 1 else "Unknown"
        
        # Determine if healthy
        is_healthy = "healthy" in disease.lower()
        
        return {
            "success": True,
            "predicted_class": predicted_class,
            "confidence": confidence,
            "crop": crop,
            "disease": disease,
            "is_healthy": is_healthy,
            "top_predictions": all_predictions,
            "message": self._get_disease_message(crop, disease, is_healthy)
        }
    
    def _get_disease_message(self, crop: str, disease: str, is_healthy: bool) -> str:
        """Generate a user-friendly message about the disease"""
        if is_healthy:
            return f"Your {crop} plant appears healthy! No disease detected."
        else:
            return f"Detected {disease} in {crop}. Please consult with agricultural experts for treatment recommendations."
    
    def get_class_names(self) -> List[str]:
        """Get list of all disease class names"""
        return self.class_names
    
    def is_loaded(self) -> bool:
        """Check if model is loaded"""
        return self.model is not None


# Global classifier instance (loaded once at startup)
_efficientnet_classifier: Optional[EfficientNetB3DiseaseClassifier] = None


def initialize_efficientnet_classifier() -> None:
    """Initialize the global EfficientNetB3 classifier"""
    global _efficientnet_classifier
    
    try:
        _efficientnet_classifier = EfficientNetB3DiseaseClassifier()
        print("✓ EfficientNetB3 disease classifier initialized")
    except Exception as e:
        print(f"ERROR initializing EfficientNetB3 classifier: {e}")
        _efficientnet_classifier = None


def get_efficientnet_classifier() -> EfficientNetB3DiseaseClassifier:
    """Get the global EfficientNetB3 classifier instance"""
    if _efficientnet_classifier is None:
        raise RuntimeError(
            "EfficientNetB3 classifier not initialized. "
            "Call initialize_efficientnet_classifier() first."
        )
    return _efficientnet_classifier
