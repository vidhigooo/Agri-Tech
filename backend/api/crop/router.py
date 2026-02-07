"""
Crop Recommendation Router

API endpoints for crop recommendation based on soil and climate parameters
"""
from fastapi import APIRouter, HTTPException
from typing import Dict, List
import pandas as pd

from ..crop_inference import get_recommender
from .schemas import CropRecommendationRequest, CropRecommendationResponse


router = APIRouter(
    prefix="/crop",
    tags=["crop-recommendation"]
)


@router.get("/health")
async def health_check() -> Dict:
    """
    Health check endpoint for crop recommendation service
    
    Returns:
        Service status and model information
    """
    try:
        recommender = get_recommender()
        
        return {
            "status": "healthy",
            "service": "Crop Recommendation (LightGBM)",
            "model_loaded": recommender.is_loaded(),
            "required_features": recommender.FEATURE_NAMES,
            "model_type": "LightGBM Classifier",
            "description": "Recommends crops based on soil nutrients and climate conditions"
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "error": str(e)
        }


@router.get("/features")
async def get_required_features() -> Dict:
    """
    Get list of required features for crop recommendation
    
    Returns:
        Dictionary with feature names and descriptions
    """
    return {
        "required_features": [
            {
                "name": "N",
                "description": "Nitrogen content in soil",
                "unit": "kg/ha",
                "type": "float",
                "range": "0+"
            },
            {
                "name": "P",
                "description": "Phosphorus content in soil",
                "unit": "kg/ha",
                "type": "float",
                "range": "0+"
            },
            {
                "name": "K",
                "description": "Potassium content in soil",
                "unit": "kg/ha",
                "type": "float",
                "range": "0+"
            },
            {
                "name": "temperature",
                "description": "Average temperature",
                "unit": "°C",
                "type": "float",
                "range": "-50 to 60"
            },
            {
                "name": "humidity",
                "description": "Relative humidity",
                "unit": "%",
                "type": "float",
                "range": "0 to 100"
            },
            {
                "name": "ph",
                "description": "Soil pH value",
                "unit": "pH",
                "type": "float",
                "range": "0 to 14"
            },
            {
                "name": "rainfall",
                "description": "Average rainfall",
                "unit": "mm",
                "type": "float",
                "range": "0+"
            }
        ],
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


@router.post("/recommend", response_model=CropRecommendationResponse)
async def recommend_crop(request: CropRecommendationRequest) -> CropRecommendationResponse:
    """
    Recommend crop based on soil and climate parameters
    
    This endpoint uses a trained LightGBM model to recommend the most suitable
    crop based on soil nutrients (N, P, K), climate conditions (temperature,
    humidity, rainfall), and soil pH.
    
    Args:
        request: JSON body with soil and climate features
        
    Returns:
        Crop recommendation with confidence score and probabilities for all crops
        
    Example:
        ```
        POST /crop/recommend
        Content-Type: application/json
        
        {
            "N": 90,
            "P": 42,
            "K": 43,
            "temperature": 20.87,
            "humidity": 82.0,
            "ph": 6.5,
            "rainfall": 202.93
        }
        ```
        
    Response:
        ```json
        {
            "success": true,
            "recommended_crop": "rice",
            "confidence": 0.95,
            "all_crop_probabilities": {
                "rice": 0.95,
                "wheat": 0.03,
                "maize": 0.02
            },
            "input_features": {
                "N": 90,
                "P": 42,
                ...
            }
        }
        ```
    """
    try:
        # Get crop recommender
        recommender = get_recommender()
        
        # Convert request to dictionary
        features = request.model_dump()
        
        # Run inference
        recommended_crop, confidence, all_probabilities = recommender.predict(features)
        
        # Return successful recommendation
        return CropRecommendationResponse(
            success=True,
            recommended_crop=recommended_crop,
            confidence=confidence,
            all_crop_probabilities=all_probabilities,
            input_features=features,
            error=None
        )
    
    except ValueError as e:
        # Validation error
        return CropRecommendationResponse(
            success=False,
            input_features=request.model_dump(),
            error=f"Invalid input: {str(e)}"
        )
    
    except RuntimeError as e:
        # Model not loaded
        return CropRecommendationResponse(
            success=False,
            input_features=request.model_dump(),
            error="Crop recommendation model not available"
        )
    
    except Exception as e:
        # Handle any unexpected errors
        print(f"Error during crop recommendation: {e}")
        return CropRecommendationResponse(
            success=False,
            input_features=request.model_dump(),
            error=f"Recommendation failed: {str(e)}"
        )


@router.post("/recommend/batch")
async def recommend_crop_batch(requests: List[CropRecommendationRequest]) -> Dict:
    """
    Batch crop recommendation for multiple sets of parameters
    
    Process multiple crop recommendation requests in a single call
    
    Args:
        requests: List of crop recommendation requests (max 50)
        
    Returns:
        List of recommendations for each input
    """
    if len(requests) > 50:
        raise HTTPException(
            status_code=400,
            detail="Maximum 50 requests allowed per batch"
        )
    
    results = []
    recommender = get_recommender()
    
    for idx, request in enumerate(requests):
        try:
            features = request.model_dump()
            recommended_crop, confidence, all_probabilities = recommender.predict(features)
            
            results.append({
                "index": idx,
                "success": True,
                "recommended_crop": recommended_crop,
                "confidence": confidence,
                "all_crop_probabilities": all_probabilities,
                "input_features": features
            })
            
        except Exception as e:
            results.append({
                "index": idx,
                "success": False,
                "input_features": request.model_dump(),
                "error": str(e)
            })
    
    return {
        "total_requests": len(requests),
        "successful": sum(1 for r in results if r.get("success", False)),
        "failed": sum(1 for r in results if not r.get("success", False)),
        "results": results
    }


@router.get("/crops")
async def get_available_crops() -> Dict:
    """
    Get list of all crops the model can recommend
    
    Returns:
        List of crop names the model was trained on
    """
    try:
        recommender = get_recommender()
        
        # Try to get crop names from the model
        try:
            crops = list(recommender.model.classes_)
            return {
                "success": True,
                "total_crops": len(crops),
                "crops": sorted(crops)
            }
        except AttributeError:
            return {
                "success": False,
                "error": "Model does not expose crop classes"
            }
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error fetching crops: {str(e)}"
        )


@router.post("/recommend/top-k")
async def recommend_top_k_crops(
    request: CropRecommendationRequest,
    k: int = 3
) -> Dict:
    """
    Get top K crop recommendations
    
    Args:
        request: Soil and climate parameters
        k: Number of top recommendations to return (default: 3)
        
    Returns:
        Top K crop recommendations with confidence scores
    """
    if k < 1 or k > 20:
        raise HTTPException(
            status_code=400,
            detail="k must be between 1 and 20"
        )
    
    try:
        recommender = get_recommender()
        features = request.model_dump()
        
        # Get prediction
        recommended_crop, confidence, all_probabilities = recommender.predict(features)
        
        # Sort crops by probability
        sorted_crops = sorted(
            all_probabilities.items(),
            key=lambda x: x[1],
            reverse=True
        )[:k]
        
        return {
            "success": True,
            "top_recommendations": [
                {
                    "rank": idx + 1,
                    "crop": crop,
                    "confidence": prob,
                    "percentage": f"{prob * 100:.2f}%"
                }
                for idx, (crop, prob) in enumerate(sorted_crops)
            ],
            "input_features": features
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error: {str(e)}"
        )
