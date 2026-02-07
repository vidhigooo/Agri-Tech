"""
EfficientNetB3 Disease Prediction Router

This module provides API endpoints for plant disease prediction using
the high-accuracy EfficientNetB3 model (99.30% accuracy)
"""
from fastapi import APIRouter, File, UploadFile, HTTPException
from fastapi.responses import JSONResponse
from PIL import Image
import io
from typing import Dict, List

from ..disease_efficientnet import get_efficientnet_classifier


router = APIRouter(
    prefix="/disease",
    tags=["disease-efficientnet"]
)


@router.get("/health")
async def health_check() -> Dict:
    """
    Health check endpoint for disease prediction service
    
    Returns:
        Service status and model information
    """
    try:
        classifier = get_efficientnet_classifier()
        
        return {
            "status": "healthy",
            "service": "EfficientNetB3 Disease Prediction",
            "model_accuracy": "99.30%",
            "model_loaded": classifier.is_loaded(),
            "num_classes": len(classifier.get_class_names()),
            "input_size": f"{classifier.img_size}x{classifier.img_size}",
            "supported_crops": [
                "Tomato", "Potato", "Pepper (Bell)"
            ]
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "error": str(e)
        }


@router.get("/classes")
async def get_disease_classes() -> Dict:
    """
    Get list of all disease classes the model can predict
    
    Returns:
        Dictionary containing all 15 disease classes
    """
    try:
        classifier = get_efficientnet_classifier()
        class_names = classifier.get_class_names()
        
        # Parse classes by crop
        classes_by_crop = {}
        for class_name in class_names:
            # Handle different naming formats
            if "Pepper__bell" in class_name:
                crop = "Pepper (Bell)"
                disease = class_name.split("___")[1].replace("_", " ")
            elif "___" in class_name:
                parts = class_name.split("___")
                crop = parts[0].replace("_", " ")
                disease = parts[1].replace("_", " ")
            elif "__" in class_name:
                parts = class_name.split("__")
                crop = parts[0].replace("_", " ")
                disease = parts[1].replace("_", " ")
            else:
                parts = class_name.split("_", 1)
                crop = parts[0] if len(parts) > 0 else "Unknown"
                disease = parts[1].replace("_", " ") if len(parts) > 1 else "Unknown"
            
            if crop not in classes_by_crop:
                classes_by_crop[crop] = []
            classes_by_crop[crop].append(disease)
        
        return {
            "total_classes": len(class_names),
            "all_classes": class_names,
            "classes_by_crop": classes_by_crop,
            "crops": list(classes_by_crop.keys())
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching classes: {str(e)}")


@router.post("/predict")
async def predict_disease(file: UploadFile = File(...)) -> Dict:
    """
    Predict plant disease from uploaded image using EfficientNetB3
    
    This endpoint uses the high-accuracy EfficientNetB3 model (99.30% accuracy)
    trained on Plant Village dataset
    
    Args:
        file: Uploaded plant image (JPG, PNG, etc.)
        
    Returns:
        Prediction results including:
        - Predicted disease class
        - Confidence score
        - Top 5 predictions
        - Crop name
        - Disease name
        - Health status
        - Recommendation message
        
    Example:
        ```
        POST /disease/predict
        Content-Type: multipart/form-data
        
        file: <image file>
        ```
        
    Response:
        ```json
        {
            "success": true,
            "predicted_class": "Tomato___Late_blight",
            "confidence": 0.9876,
            "crop": "Tomato",
            "disease": "Late blight",
            "is_healthy": false,
            "top_predictions": {
                "Tomato___Late_blight": 0.9876,
                "Tomato___Early_blight": 0.0089,
                ...
            },
            "message": "Detected Late blight in Tomato. Please consult..."
        }
        ```
    """
    try:
        # Validate file
        if not file.content_type.startswith('image/'):
            raise HTTPException(
                status_code=400, 
                detail=f"Invalid file type: {file.content_type}. Please upload an image."
            )
        
        # Read image
        contents = await file.read()
        image = Image.open(io.BytesIO(contents))
        
        # Get classifier
        classifier = get_efficientnet_classifier()
        
        # Run prediction with detailed results
        result = classifier.predict_with_details(image)
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500, 
            detail=f"Error processing image: {str(e)}"
        )


@router.post("/predict/simple")
async def predict_disease_simple(file: UploadFile = File(...)) -> Dict:
    """
    Simplified disease prediction endpoint
    
    Returns only the top prediction without detailed breakdown
    
    Args:
        file: Uploaded plant image
        
    Returns:
        Simple prediction with crop, disease, and confidence
    """
    try:
        # Validate file
        if not file.content_type.startswith('image/'):
            raise HTTPException(
                status_code=400, 
                detail=f"Invalid file type: {file.content_type}. Please upload an image."
            )
        
        # Read image
        contents = await file.read()
        image = Image.open(io.BytesIO(contents))
        
        # Get classifier
        classifier = get_efficientnet_classifier()
        
        # Run prediction
        predicted_class, confidence, _ = classifier.predict(image, top_k=1)
        
        # Parse class name with proper handling of different formats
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
            parts = predicted_class.split("_", 1)
            crop = parts[0] if len(parts) > 0 else "Unknown"
            disease = parts[1].replace("_", " ") if len(parts) > 1 else "Unknown"
        
        is_healthy = "healthy" in disease.lower()
        
        return {
            "success": True,
            "crop": crop,
            "disease": disease,
            "confidence": confidence,
            "is_healthy": is_healthy
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500, 
            detail=f"Error processing image: {str(e)}"
        )


@router.post("/predict/batch")
async def predict_disease_batch(files: List[UploadFile] = File(...)) -> Dict:
    """
    Batch disease prediction for multiple images
    
    Process multiple plant images in a single request
    
    Args:
        files: List of uploaded plant images
        
    Returns:
        List of predictions for each image
    """
    if len(files) > 10:
        raise HTTPException(
            status_code=400,
            detail="Maximum 10 images allowed per batch request"
        )
    
    results = []
    classifier = get_efficientnet_classifier()
    
    for idx, file in enumerate(files):
        try:
            # Validate file
            if not file.content_type.startswith('image/'):
                results.append({
                    "filename": file.filename,
                    "success": False,
                    "error": f"Invalid file type: {file.content_type}"
                })
                continue
            
            # Read and predict
            contents = await file.read()
            image = Image.open(io.BytesIO(contents))
            
            result = classifier.predict_with_details(image)
            result["filename"] = file.filename
            result["index"] = idx
            
            results.append(result)
            
        except Exception as e:
            results.append({
                "filename": file.filename,
                "index": idx,
                "success": False,
                "error": str(e)
            })
    
    return {
        "total_images": len(files),
        "successful": sum(1 for r in results if r.get("success", False)),
        "failed": sum(1 for r in results if not r.get("success", False)),
        "results": results
    }
