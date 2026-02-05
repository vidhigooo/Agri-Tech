"""
Crop recommendation inference logic

This module handles:
- Loading the trained LightGBM crop recommendation model
- Processing input features (N, P, K, temperature, humidity, pH, rainfall)
- Running inference and returning crop predictions
"""
import os
import joblib
import numpy as np
import pandas as pd
from typing import Tuple, Dict


class CropRecommender:
    """
    Crop Recommendation System
    
    Loads a pre-trained LightGBM model and provides crop recommendations
    based on soil and climate parameters.
    
    Expected features (7 inputs):
    - N: Nitrogen content in soil
    - P: Phosphorus content in soil
    - K: Potassium content in soil
    - temperature: Temperature in Celsius
    - humidity: Relative humidity in %
    - ph: pH value of soil
    - rainfall: Rainfall in mm
    """
    
    # Feature names (must match training data order)
    FEATURE_NAMES = ['N', 'P', 'K', 'temperature', 'humidity', 'ph', 'rainfall']
    
    def __init__(self, model_path: str):
        """
        Initialize the crop recommender
        
        Args:
            model_path: Path to the saved LightGBM model (.joblib file)
        """
        self.model = None
        
        # Load the model
        print(f"Loading crop recommendation model from: {model_path}")
        if not os.path.exists(model_path):
            raise FileNotFoundError(f"Model file not found: {model_path}")
        
        self.model = joblib.load(model_path)
        print(f"✓ Crop recommendation model loaded successfully")
        
        # Note: In production, scaler and label_encoder should also be saved and loaded
        # For now, the model expects features in their original scale
        # TODO: Load scaler.joblib and label_encoder.joblib if available
    
    def validate_features(self, features: Dict[str, float]) -> bool:
        """
        Validate that all required features are present
        
        Args:
            features: Dictionary of feature names to values
            
        Returns:
            True if valid, raises ValueError otherwise
        """
        missing = set(self.FEATURE_NAMES) - set(features.keys())
        if missing:
            raise ValueError(f"Missing required features: {missing}")
        
        extra = set(features.keys()) - set(self.FEATURE_NAMES)
        if extra:
            raise ValueError(f"Unexpected features: {extra}")
        
        return True
    
    def preprocess_features(self, features: Dict[str, float]) -> pd.DataFrame:
        """
        Preprocess features for model input
        
        Args:
            features: Dictionary with keys: N, P, K, temperature, humidity, ph, rainfall
            
        Returns:
            DataFrame with features in correct order
        """
        # Validate features
        self.validate_features(features)
        
        # Create DataFrame with features in correct order
        # LightGBM models trained with DataFrames expect column names
        feature_values = [features[name] for name in self.FEATURE_NAMES]
        df = pd.DataFrame([feature_values], columns=self.FEATURE_NAMES)
        
        # Note: If scaler was used during training, apply it here
        # scaled_df = scaler.transform(df)
        # For now, assuming model works with raw values or client sends scaled data
        
        return df
    
    def predict(self, features: Dict[str, float]) -> Tuple[str, float, Dict[str, float]]:
        """
        Recommend crop based on soil and climate features
        
        Args:
            features: Dictionary with soil and climate parameters
                     {
                         'N': 90,
                         'P': 42,
                         'K': 43,
                         'temperature': 20.87,
                         'humidity': 82.00,
                         'ph': 6.50,
                         'rainfall': 202.93
                     }
            
        Returns:
            Tuple of (recommended_crop, confidence, all_probabilities_dict)
            - recommended_crop: Name of the recommended crop
            - confidence: Confidence score (0-1) for the recommendation
            - all_probabilities_dict: Dictionary mapping all crops to probabilities
        """
        # Preprocess features
        processed_features = self.preprocess_features(features)
        
        # Get prediction
        prediction = self.model.predict(processed_features)
        recommended_crop = prediction[0]
        
        # Get probabilities if available
        try:
            probabilities = self.model.predict_proba(processed_features)[0]
            
            # Get class names from the model
            classes = self.model.classes_
            
            # Find the probability of the predicted class
            predicted_idx = np.where(classes == recommended_crop)[0][0]
            confidence = float(probabilities[predicted_idx])
            
            # Create dictionary of all class probabilities
            all_probabilities = {
                str(crop): float(prob)
                for crop, prob in zip(classes, probabilities)
            }
        except AttributeError:
            # Model doesn't support predict_proba
            confidence = 1.0
            all_probabilities = {str(recommended_crop): 1.0}
        
        return str(recommended_crop), confidence, all_probabilities
    
    def is_loaded(self) -> bool:
        """Check if the model is loaded and ready"""
        return self.model is not None


# Global recommender instance (loaded once when the app starts)
_recommender = None


def get_recommender() -> CropRecommender:
    """
    Get the global crop recommender instance
    
    This ensures the model is loaded only once and reused across requests.
    """
    global _recommender
    if _recommender is None:
        raise RuntimeError("Crop recommender not initialized. Call initialize_recommender() first.")
    return _recommender


def initialize_recommender(model_path: str):
    """
    Initialize the global crop recommender instance
    
    Should be called once during FastAPI startup.
    
    Args:
        model_path: Path to the LightGBM model file
    """
    global _recommender
    _recommender = CropRecommender(model_path)
    print("✓ Crop recommender initialized and ready for inference")
