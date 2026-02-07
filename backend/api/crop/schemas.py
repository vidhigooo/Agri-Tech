"""
Pydantic schemas for crop recommendation API
"""
from pydantic import BaseModel, Field
from typing import Optional, Dict


class CropRecommendationRequest(BaseModel):
    """
    Request body for crop recommendation
    
    All soil and climate parameters required for crop prediction
    """
    N: float = Field(..., description="Nitrogen content in soil (kg/ha)", ge=0)
    P: float = Field(..., description="Phosphorus content in soil (kg/ha)", ge=0)
    K: float = Field(..., description="Potassium content in soil (kg/ha)", ge=0)
    temperature: float = Field(..., description="Temperature in Celsius", ge=-50, le=60)
    humidity: float = Field(..., description="Relative humidity in %", ge=0, le=100)
    ph: float = Field(..., description="pH value of soil", ge=0, le=14)
    rainfall: float = Field(..., description="Rainfall in mm", ge=0)

    class Config:
        json_schema_extra = {
            "example": {
                "N": 90,
                "P": 42,
                "K": 43,
                "temperature": 20.87,
                "humidity": 82.0,
                "ph": 6.5,
                "rainfall": 202.93
            }
        }


class CropRecommendationResponse(BaseModel):
    """Response from crop recommendation endpoint"""
    success: bool
    recommended_crop: Optional[str] = None
    confidence: Optional[float] = None
    all_crop_probabilities: Optional[Dict[str, float]] = None
    input_features: Optional[Dict[str, float]] = None
    error: Optional[str] = None
