"""
Pydantic models for API request/response validation
"""
from pydantic import BaseModel, Field
from typing import Optional, Dict, List


class PredictionResponse(BaseModel):
    """
    Standard JSON response schema for plant disease predictions
    
    Fields:
        success: Whether the prediction was successful
        predicted_class: The top predicted disease class
        confidence: Confidence score (0-1) for the top prediction
        all_class_probabilities: Dictionary mapping all class names to their probabilities
        error: Error message if prediction failed, null otherwise
    """
    success: bool
    predicted_class: Optional[str] = None
    confidence: Optional[float] = None
    all_class_probabilities: Optional[Dict[str, float]] = None
    error: Optional[str] = None


class CropRecommendationRequest(BaseModel):
    """
    Request schema for crop recommendation
    
    All values should be numeric. Typical ranges:
    - N (Nitrogen): 0-140 kg/ha
    - P (Phosphorus): 5-145 kg/ha
    - K (Potassium): 5-205 kg/ha
    - temperature: 8-44 °C
    - humidity: 14-100 %
    - ph: 3.5-9.9
    - rainfall: 20-300 mm
    """
    N: float = Field(..., description="Nitrogen content in soil (kg/ha)")
    P: float = Field(..., description="Phosphorus content in soil (kg/ha)")
    K: float = Field(..., description="Potassium content in soil (kg/ha)")
    temperature: float = Field(..., description="Temperature in Celsius")
    humidity: float = Field(..., description="Relative humidity in percentage")
    ph: float = Field(..., description="pH value of soil")
    rainfall: float = Field(..., description="Rainfall in mm")


class CropRecommendationResponse(BaseModel):
    """
    Standard JSON response schema for crop recommendations
    
    Fields:
        success: Whether the recommendation was successful
        recommended_crop: The recommended crop
        confidence: Confidence score (0-1) for the recommendation
        all_crop_probabilities: Dictionary mapping all crops to their probabilities
        input_features: Echo back the input features for verification
        error: Error message if recommendation failed, null otherwise
    """
    success: bool
    recommended_crop: Optional[str] = None
    confidence: Optional[float] = None
    all_crop_probabilities: Optional[Dict[str, float]] = None
    input_features: Optional[Dict[str, float]] = None
    error: Optional[str] = None


class HealthCheckResponse(BaseModel):
    """Health check response"""
    status: str
    model_loaded: bool
    crop_model_loaded: Optional[bool] = None
    num_classes: int
