"""
FastAPI Backend for Plant Disease Image Classification

This is the main entry point for the API server.

To start the server:
    uvicorn api.main:app --reload --host 0.0.0.0 --port 8000

The server will run at:
    http://localhost:8000

API Documentation:
    http://localhost:8000/docs (Swagger UI)
    http://localhost:8000/redoc (ReDoc)
"""
import os
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from PIL import Image
import io
from contextlib import asynccontextmanager

from .inference import initialize_classifier, get_classifier
from .crop_inference import initialize_recommender, get_recommender
from .disease_efficientnet import initialize_efficientnet_classifier
from .disease.router import router as disease_router
from .crop.router import router as crop_router
from .stt import initialize_whisper
from .stt.router import router as stt_router
from .tts import initialize_tts
from .tts.router import router as tts_router
from .llm import initialize_llm
from .llm.router import router as llm_router
from .weather_crop.router import router as weather_crop_router
from .schemas import (
    PredictionResponse, 
    CropRecommendationRequest,
    CropRecommendationResponse,
    HealthCheckResponse
)


# ============================================================================
# CONFIGURATION
# ============================================================================

# Path to model files (relative to backend directory)
MODEL_DIR = os.path.join(os.path.dirname(__file__), "..", "ML", "Models")

# Plant disease model
MODEL_PATH = os.path.join(MODEL_DIR, "plant_disease_model.keras")
CLASS_NAMES_PATH = os.path.join(MODEL_DIR, "class_names.json")

# Crop recommendation model
CROP_MODEL_PATH = os.path.join(MODEL_DIR, "crop_recommendation_lgbm_model.joblib")
CROP_SCALER_PATH = os.path.join(MODEL_DIR, "crop_scaler.joblib")
CROP_LABEL_ENCODER_PATH = os.path.join(MODEL_DIR, "crop_label_encoder.joblib")

# LLM model (Gemma)
LLM_MODEL_PATH = os.path.join(MODEL_DIR, "gemma-3-270m-it.Q4_K_M.gguf")

# Note: If class_names.json doesn't exist in the Models directory,
# you may need to copy it from the Notebooks directory


# ============================================================================
# LIFESPAN CONTEXT (Model Loading on Startup)
# ============================================================================

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan context manager for FastAPI
    
    This runs on startup and shutdown:
    - Startup: Load both models once (shared across all requests)
    - Shutdown: Cleanup if needed
    """
    print("\n" + "=" * 80)
    print("FASTAPI SERVER STARTUP")
    print("=" * 80)
    
    # Check if plant disease model files exist
    if not os.path.exists(MODEL_PATH):
        print(f"ERROR: Plant disease model file not found at {MODEL_PATH}")
        print("Please ensure the model file exists before starting the server.")
        raise FileNotFoundError(f"Model not found: {MODEL_PATH}")
    
    if not os.path.exists(CLASS_NAMES_PATH):
        print(f"WARNING: Class names file not found at {CLASS_NAMES_PATH}")
        print("You may need to create this file with the list of class names.")
    
    # Load the plant disease model
    try:
        initialize_classifier(MODEL_PATH, CLASS_NAMES_PATH)
        print("✓ Plant disease model loaded successfully!")
    except Exception as e:
        print(f"ERROR loading plant disease model: {e}")
        raise
    
    # Load the crop recommendation model
    if os.path.exists(CROP_MODEL_PATH):
        try:
            initialize_recommender(CROP_MODEL_PATH, CROP_SCALER_PATH, CROP_LABEL_ENCODER_PATH)
            print("✓ Crop recommendation model loaded successfully!")
        except Exception as e:
            print(f"WARNING: Could not load crop recommendation model: {e}")
            print("Crop recommendation endpoint will not be available.")
    else:
        print(f"INFO: Crop recommendation model not found at {CROP_MODEL_PATH}")
        print("Crop recommendation endpoint will not be available.")
    
    # Load the Whisper model for Speech-to-Text
    try:
        initialize_whisper(model_name="base")  # Using 'base' model for balance
        print("✓ Whisper STT model loaded successfully!")
    except Exception as e:
        print(f"WARNING: Could not load Whisper model: {e}")
        print("Speech-to-text endpoint will not be available.")
    
    # Load the Coqui TTS model for Text-to-Speech
    try:
        initialize_tts()  # Using default multilingual model
        print("✓ Coqui TTS model loaded successfully!")
    except Exception as e:
        print(f"WARNING: Could not load TTS model: {e}")
        print("Text-to-speech endpoint will not be available.")
    
    # Load the LLM model (Gemma) - will auto-download if not present
    try:
        initialize_llm(model_path=LLM_MODEL_PATH, n_ctx=2048, n_threads=4)
        print("✓ LLM model (Gemma) loaded successfully!")
    except Exception as e:
        print(f"WARNING: Could not load LLM model: {e}")
        print("LLM generation endpoint will not be available.")
    
    # Load the EfficientNetB3 disease model (99.30% accuracy)
    try:
        initialize_efficientnet_classifier()
        print("✓ EfficientNetB3 disease model loaded successfully!")
    except Exception as e:
        print(f"WARNING: Could not load EfficientNetB3 model: {e}")
        print("EfficientNetB3 disease prediction endpoint will not be available.")
    
    print("=" * 80)
    print("Server is ready to accept requests")
    print("=" * 80 + "\n")
    
    yield  # Server runs here
    
    # Cleanup on shutdown (if needed)
    print("\nShutting down server...")


# ============================================================================
# FASTAPI APP
# ============================================================================

app = FastAPI(
    title="Plant Disease Classifier API",
    description="Deep learning API for plant disease classification from images",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware (allows React Native frontend to access the API)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your frontend domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include STT router
app.include_router(stt_router)

# Include TTS router
app.include_router(tts_router)

# Include LLM router
app.include_router(llm_router)

# Include EfficientNetB3 Disease router
app.include_router(disease_router)

# Include Crop Recommendation router
app.include_router(crop_router)

# Include Weather-based Crop Recommendation router
app.include_router(weather_crop_router)

# ============================================================================
# API ENDPOINTS
# ============================================================================

@app.get("/", tags=["Health"])
async def root():
    """Root endpoint - basic server info"""
    return {
        "message": "Plant Disease Classifier API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health"
    }


@app.get("/health", response_model=HealthCheckResponse, tags=["Health"])
async def health_check():
    """
    Health check endpoint
    
    Returns the server status and model readiness.
    Use this to verify the server is running and both models are loaded.
    """
    try:
        classifier = get_classifier()
        disease_loaded = classifier.is_loaded()
        num_classes = classifier.get_num_classes()
    except Exception:
        disease_loaded = False
        num_classes = 0
    
    try:
        recommender = get_recommender()
        crop_loaded = recommender.is_loaded()
    except Exception:
        crop_loaded = False
    
    all_loaded = disease_loaded and crop_loaded
    
    return HealthCheckResponse(
        status="healthy" if all_loaded else "partial",
        model_loaded=disease_loaded,
        crop_model_loaded=crop_loaded,
        num_classes=num_classes
    )


@app.post("/predict", response_model=PredictionResponse, tags=["Prediction"])
async def predict_disease(file: UploadFile = File(...)):
    """
    Predict plant disease from an uploaded image
    
    Accepts:
        - file: Image file (multipart/form-data)
          Supported formats: JPEG, PNG, etc. (any PIL-supported format)
    
    Returns:
        JSON with:
        - success: true/false
        - predicted_class: Name of the predicted disease
        - confidence: Confidence score (0-1)
        - all_class_probabilities: All class probabilities as a dictionary
        - error: Error message if failed
    
    Example usage with curl:
        curl -X POST "http://localhost:8000/predict" \\
             -F "file=@path/to/image.jpg"
    
    Example usage with Python requests:
        files = {'file': open('image.jpg', 'rb')}
        response = requests.post('http://localhost:8000/predict', files=files)
        print(response.json())
    """
    try:
        # Validate file type
        if not file.content_type.startswith('image/'):
            return PredictionResponse(
                success=False,
                error=f"Invalid file type: {file.content_type}. Please upload an image."
            )
        
        # Read the image file
        image_bytes = await file.read()
        
        # Convert to PIL Image
        try:
            image = Image.open(io.BytesIO(image_bytes))
        except Exception as e:
            return PredictionResponse(
                success=False,
                error=f"Failed to open image: {str(e)}"
            )
        
        # Get classifier and run inference
        classifier = get_classifier()
        predicted_class, confidence, all_probabilities = classifier.predict(image)
        
        # Return successful prediction
        return PredictionResponse(
            success=True,
            predicted_class=predicted_class,
            confidence=confidence,
            all_class_probabilities=all_probabilities,
            error=None
        )
    
    except Exception as e:
        # Handle any unexpected errors
        print(f"Error during prediction: {e}")
        return PredictionResponse(
            success=False,
            error=f"Prediction failed: {str(e)}"
        )


# ============================================================================
# ADDITIONAL ENDPOINTS (Optional - for debugging)
# ============================================================================

@app.get("/classes", tags=["Info"])
async def get_classes():
    """
    Get list of all possible disease classes
    
    Returns the names of all classes the model can predict.
    """
    try:
        classifier = get_classifier()
        return {
            "success": True,
            "num_classes": classifier.get_num_classes(),
            "classes": classifier.class_names,
            "error": None
        }
    except Exception as e:
        return {
            "success": False,
            "num_classes": 0,
            "classes": [],
            "error": str(e)
        }


@app.post("/recommend-crop", response_model=CropRecommendationResponse, tags=["Prediction"])
async def recommend_crop(request: CropRecommendationRequest):
    """
    Recommend crop based on soil and climate parameters
    
    Accepts:
        - JSON body with soil and climate features:
          {
            "N": 90,           // Nitrogen (kg/ha)
            "P": 42,           // Phosphorus (kg/ha)
            "K": 43,           // Potassium (kg/ha)
            "temperature": 20.87,  // Temperature (°C)
            "humidity": 82.0,      // Humidity (%)
            "ph": 6.5,             // pH value
            "rainfall": 202.93     // Rainfall (mm)
          }
    
    Returns:
        JSON with:
        - success: true/false
        - recommended_crop: Name of the recommended crop
        - confidence: Confidence score (0-1)
        - all_crop_probabilities: All crop probabilities as a dictionary
        - input_features: Echo back input for verification
        - error: Error message if failed
    
    Example usage with curl:
        curl -X POST "http://localhost:8000/recommend-crop" \\
             -H "Content-Type: application/json" \\
             -d '{"N":90,"P":42,"K":43,"temperature":20.87,"humidity":82,"ph":6.5,"rainfall":202.93}'
    
    Example usage with Python requests:
        data = {
            "N": 90, "P": 42, "K": 43,
            "temperature": 20.87, "humidity": 82.0,
            "ph": 6.5, "rainfall": 202.93
        }
        response = requests.post('http://localhost:8000/recommend-crop', json=data)
        print(response.json())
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


# ============================================================================
# RUN INSTRUCTIONS
# ============================================================================

"""
TO RUN THIS SERVER:

1. Install dependencies:
   pip install -r requirements.txt

2. From the 'backend' directory, run:
   uvicorn api.main:app --reload --host 0.0.0.0 --port 8000

3. The server will start at:
   http://localhost:8000

4. Test with the test script:
   python test_api.py

5. View interactive API docs at:
   http://localhost:8000/docs

TROUBLESHOOTING:

- If model file not found: Ensure plant_disease_model.keras exists in backend/ML/Models/
- If class_names.json not found: Copy it from the training output or create it manually
- Port already in use: Change the port number in the uvicorn command
"""
