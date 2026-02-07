# EfficientNetB3 Disease Prediction API

This module provides high-accuracy plant disease prediction using the EfficientNetB3 model trained on the Plant Village dataset.

## Model Information

- **Model**: EfficientNetB3
- **Accuracy**: 99.30% validation accuracy
- **Input Size**: 224x224 RGB images
- **Classes**: 15 disease classes across 3 crops
- **Location**: `backend/ML/Notebooks/efficientnetb3-Plant Village Disease-99.30.h5`

## Supported Crops & Diseases

### Tomato (10 diseases)

1. Tomato Yellow Leaf Curl Virus
2. Spider mites (Two-spotted spider mite)
3. Tomato mosaic virus
4. Target Spot
5. Leaf Mold
6. Late blight
7. Septoria leaf spot
8. Healthy
9. Early blight
10. Bacterial spot

### Potato (3 diseases)

1. Late blight
2. Healthy
3. Early blight

### Pepper (Bell) (2 diseases)

1. Bacterial spot
2. Healthy

## API Endpoints

### 1. Health Check

**Endpoint**: `GET /disease/health`

**Description**: Check if the disease prediction service is running and model is loaded

**Response**:

```json
{
  "status": "healthy",
  "service": "EfficientNetB3 Disease Prediction",
  "model_accuracy": "99.30%",
  "model_loaded": true,
  "num_classes": 15,
  "input_size": "224x224",
  "supported_crops": ["Tomato", "Potato", "Pepper (Bell)"]
}
```

### 2. Get Disease Classes

**Endpoint**: `GET /disease/classes`

**Description**: Get list of all disease classes the model can predict

**Response**:

```json
{
  "total_classes": 15,
  "all_classes": [
    "Tomato__Tomato_YellowLeaf__Curl_Virus",
    "Tomato_Spider_mites_Two_spotted_spider_mite",
    ...
  ],
  "classes_by_crop": {
    "Tomato": [
      "Tomato YellowLeaf Curl Virus",
      "Spider mites Two spotted spider mite",
      ...
    ],
    "Potato": [
      "Late blight",
      "healthy",
      "Early blight"
    ],
    "Pepper (Bell)": [
      "Bacterial spot",
      "healthy"
    ]
  },
  "crops": ["Tomato", "Potato", "Pepper (Bell)"]
}
```

### 3. Predict Disease (Detailed)

**Endpoint**: `POST /disease/predict`

**Description**: Predict plant disease from uploaded image with detailed results

**Request**:

```
POST /disease/predict
Content-Type: multipart/form-data

file: <image file>
```

**Response**:

```json
{
  "success": true,
  "predicted_class": "Tomato_Late_blight",
  "confidence": 0.9876,
  "crop": "Tomato",
  "disease": "Late blight",
  "is_healthy": false,
  "top_predictions": {
    "Tomato_Late_blight": 0.9876,
    "Tomato_Early_blight": 0.0089,
    "Tomato_Bacterial_spot": 0.0023,
    "Tomato_Leaf_Mold": 0.0008,
    "Tomato__Target_Spot": 0.0004
  },
  "message": "Detected Late blight in Tomato. Please consult with agricultural experts for treatment recommendations."
}
```

**Example (Python)**:

```python
import requests

url = "http://localhost:8000/disease/predict"
files = {'file': open('tomato_leaf.jpg', 'rb')}
response = requests.post(url, files=files)
print(response.json())
```

**Example (curl)**:

```bash
curl -X POST "http://localhost:8000/disease/predict" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@tomato_leaf.jpg"
```

### 4. Predict Disease (Simple)

**Endpoint**: `POST /disease/predict/simple`

**Description**: Simplified prediction endpoint returning only top prediction

**Request**:

```
POST /disease/predict/simple
Content-Type: multipart/form-data

file: <image file>
```

**Response**:

```json
{
  "success": true,
  "crop": "Tomato",
  "disease": "Late blight",
  "confidence": 0.9876,
  "is_healthy": false
}
```

### 5. Batch Prediction

**Endpoint**: `POST /disease/predict/batch`

**Description**: Predict diseases for multiple images in a single request (max 10 images)

**Request**:

```
POST /disease/predict/batch
Content-Type: multipart/form-data

files: <image file 1>
files: <image file 2>
...
```

**Response**:

```json
{
  "total_images": 3,
  "successful": 3,
  "failed": 0,
  "results": [
    {
      "filename": "tomato1.jpg",
      "index": 0,
      "success": true,
      "predicted_class": "Tomato_Late_blight",
      "confidence": 0.9876,
      "crop": "Tomato",
      "disease": "Late blight",
      "is_healthy": false,
      "top_predictions": {...},
      "message": "Detected Late blight in Tomato..."
    },
    {
      "filename": "potato1.jpg",
      "index": 1,
      "success": true,
      "predicted_class": "Potato___healthy",
      "confidence": 0.9932,
      "crop": "Potato",
      "disease": "healthy",
      "is_healthy": true,
      "top_predictions": {...},
      "message": "Your Potato plant appears healthy!"
    },
    ...
  ]
}
```

## Usage Examples

### Frontend Integration (React Native)

```typescript
// Upload image for disease prediction
const predictDisease = async (imageUri: string) => {
  const formData = new FormData();
  formData.append("file", {
    uri: imageUri,
    type: "image/jpeg",
    name: "plant_image.jpg",
  });

  try {
    const response = await fetch("http://localhost:8000/disease/predict", {
      method: "POST",
      body: formData,
      headers: {
        "Content-Type": "multipart/form-data",
      },
    });

    const result = await response.json();
    console.log("Prediction:", result);

    if (result.is_healthy) {
      alert(`Your ${result.crop} plant is healthy!`);
    } else {
      alert(
        `Detected ${result.disease} in ${result.crop} (${(result.confidence * 100).toFixed(1)}% confidence)`,
      );
    }
  } catch (error) {
    console.error("Error:", error);
  }
};
```

### Python Client

```python
import requests
from pathlib import Path

def predict_disease(image_path):
    """Predict disease from image"""
    url = "http://localhost:8000/disease/predict"

    with open(image_path, 'rb') as f:
        files = {'file': f}
        response = requests.post(url, files=files)

    if response.status_code == 200:
        result = response.json()
        print(f"Crop: {result['crop']}")
        print(f"Disease: {result['disease']}")
        print(f"Confidence: {result['confidence']:.2%}")
        print(f"Healthy: {result['is_healthy']}")
        return result
    else:
        print(f"Error: {response.status_code}")
        return None

# Example usage
result = predict_disease("tomato_leaf.jpg")
```

## Testing

Run the test script to verify all endpoints:

```bash
cd backend
python test_disease_efficientnet.py
```

Or test individual endpoints:

```bash
# Health check
curl http://localhost:8000/disease/health

# Get classes
curl http://localhost:8000/disease/classes

# Predict disease
curl -X POST "http://localhost:8000/disease/predict" \
  -F "file=@path/to/image.jpg"
```

## Model Location

⚠️ **Important**: The model files are located in `backend/ML/Notebooks/` directory and **should not be moved**. The service automatically loads the model from this location.

Model files:

- `efficientnetb3-Plant Village Disease-99.30.h5` (241 MB) - Main model file
- `efficientnetb3-Plant Village Disease-weights.h5` - Model weights (backup)

## Integration with Main API

The disease prediction endpoints are automatically registered when the FastAPI server starts:

```python
# In api/main.py
from .disease.router import router as disease_router
from .disease_efficientnet import initialize_efficientnet_classifier

# Initialize model on startup
@asynccontextmanager
async def lifespan(app: FastAPI):
    # ... other initializations ...

    # Load EfficientNetB3 model
    try:
        initialize_efficientnet_classifier()
        print("✓ EfficientNetB3 disease model loaded successfully!")
    except Exception as e:
        print(f"WARNING: Could not load EfficientNetB3 model: {e}")

    yield

# Register router
app.include_router(disease_router)
```

## API Documentation

Once the server is running, visit:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

Both provide interactive API documentation where you can test the endpoints directly.

## Error Handling

All endpoints return proper HTTP status codes:

- `200 OK`: Successful prediction
- `400 Bad Request`: Invalid file type or input
- `500 Internal Server Error`: Model loading or prediction error

Error response format:

```json
{
  "detail": "Error message describing what went wrong"
}
```

## Performance

- **Model Loading**: ~2-3 seconds on first startup
- **Prediction Time**: ~50-200ms per image (depends on hardware)
- **Memory Usage**: ~1.5 GB (model + TensorFlow runtime)
- **Batch Processing**: Can handle up to 10 images per request

## Future Enhancements

Potential improvements:

1. Add confidence threshold filtering
2. Implement caching for repeated predictions
3. Add treatment recommendations for each disease
4. Support for more crop types
5. Real-time video stream analysis
6. Multi-language support for disease names
