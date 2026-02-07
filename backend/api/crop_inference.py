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
    
    def __init__(self, model_path: str, scaler_path: str = None, label_encoder_path: str = None):
        """
        Initialize the crop recommender
        
        Args:
            model_path: Path to the saved LightGBM model (.joblib file)
            scaler_path: Path to the saved StandardScaler (.joblib file)
            label_encoder_path: Path to the saved LabelEncoder (.joblib file)
        """
        self.model = None
        self.scaler = None
        self.label_encoder = None
        
        # Load the model
        print(f"Loading crop recommendation model from: {model_path}")
        if not os.path.exists(model_path):
            raise FileNotFoundError(f"Model file not found: {model_path}")
        
        self.model = joblib.load(model_path)
        print(f"✓ Crop recommendation model loaded successfully")
        
        # Load the scaler if path provided
        if scaler_path is None:
            # Try to find scaler in same directory as model
            model_dir = os.path.dirname(model_path)
            scaler_path = os.path.join(model_dir, "crop_scaler.joblib")
        
        if os.path.exists(scaler_path):
            self.scaler = joblib.load(scaler_path)
            print(f"✓ Feature scaler loaded successfully from: {scaler_path}")
        else:
            print(f"WARNING: Scaler not found at {scaler_path}")
            print("WARNING: Predictions may be incorrect without feature scaling!")
        
        # Load the label encoder if path provided
        if label_encoder_path is None:
            # Try to find label encoder in same directory as model
            model_dir = os.path.dirname(model_path)
            label_encoder_path = os.path.join(model_dir, "crop_label_encoder.joblib")
        
        if os.path.exists(label_encoder_path):
            self.label_encoder = joblib.load(label_encoder_path)
            print(f"✓ Label encoder loaded successfully from: {label_encoder_path}")
        else:
            print(f"INFO: Label encoder not found at {label_encoder_path}")
            print("INFO: Will use model's raw output for crop names")
    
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
            DataFrame with features in correct order and scaled
        """
        # Validate features
        self.validate_features(features)
        
        # Create DataFrame with features in correct order
        # LightGBM models trained with DataFrames expect column names
        feature_values = [features[name] for name in self.FEATURE_NAMES]
        df = pd.DataFrame([feature_values], columns=self.FEATURE_NAMES)
        
        # Apply scaler if available (IMPORTANT: Model was trained with scaled features)
        if self.scaler is not None:
            df_scaled = pd.DataFrame(
                self.scaler.transform(df),
                columns=self.FEATURE_NAMES
            )
            return df_scaled
        else:
            print("WARNING: Using unscaled features - predictions may be incorrect!")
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
        
        # Get prediction (model outputs encoded integers: 0, 1, 2, ...)
        prediction = self.model.predict(processed_features)
        predicted_label = int(prediction[0])
        
        # Decode the prediction using label encoder
        # The model was trained with label-encoded targets, so predictions are integers
        if self.label_encoder is not None:
            try:
                recommended_crop = self.label_encoder.inverse_transform([predicted_label])[0]
            except Exception as e:
                print(f"ERROR: Could not decode label {predicted_label}: {e}")
                print(f"Label encoder classes: {self.label_encoder.classes_}")
                # Fallback to using the integer as string
                recommended_crop = f"crop_{predicted_label}"
        else:
            # No label encoder available - this shouldn't happen
            print("WARNING: Label encoder not available, using raw prediction")
            recommended_crop = str(predicted_label)
        
        # Get probabilities if available
        try:
            probabilities = self.model.predict_proba(processed_features)[0]
            
            # Get class labels from the model (these are integers: 0, 1, 2, ...)
            classes = self.model.classes_
            
            # Decode all class labels to crop names
            if self.label_encoder is not None:
                try:
                    decoded_classes = self.label_encoder.inverse_transform(classes)
                except Exception as e:
                    print(f"ERROR decoding classes: {e}")
                    decoded_classes = [f"crop_{c}" for c in classes]
            else:
                decoded_classes = [f"crop_{c}" for c in classes]
            
            # Find the probability of the predicted class
            predicted_idx = np.where(classes == predicted_label)[0][0]
            confidence = float(probabilities[predicted_idx])
            
            # Create dictionary of all class probabilities (with decoded crop names)
            all_probabilities = {
                str(crop): float(prob)
                for crop, prob in zip(decoded_classes, probabilities)
            }
        except AttributeError:
            # Model doesn't support predict_proba
            confidence = 1.0
            all_probabilities = {str(recommended_crop): 1.0}
        except Exception as e:
            print(f"ERROR getting probabilities: {e}")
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


def initialize_recommender(model_path: str, scaler_path: str = None, label_encoder_path: str = None):
    """
    Initialize the global crop recommender instance
    
    Should be called once during FastAPI startup.
    
    Args:
        model_path: Path to the LightGBM model file
        scaler_path: Path to the StandardScaler file (optional, will auto-detect if None)
        label_encoder_path: Path to the LabelEncoder file (optional, will auto-detect if None)
    """
    global _recommender
    _recommender = CropRecommender(model_path, scaler_path, label_encoder_path)
    print("✓ Crop recommender initialized and ready for inference")
