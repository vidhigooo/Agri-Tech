# Crop Recommendation API Documentation

This API provides intelligent crop recommendations based on soil nutrients and climate conditions using a trained LightGBM machine learning model.

## Model Information

- **Model**: LightGBM Classifier
- **Location**: `backend/ML/Models/crop_recommendation_lgbm_model.joblib`
- **Input Features**: 7 parameters (N, P, K, temperature, humidity, pH, rainfall)
- **Output**: Crop recommendation with confidence scores

## API Endpoints

### 1. Health Check

**Endpoint**: `GET /crop/health`

**Description**: Check if the crop recommendation service is running and model is loaded

**Response**:

```json
{
  "status": "healthy",
  "service": "Crop Recommendation (LightGBM)",
  "model_loaded": true,
  "required_features": [
    "N",
    "P",
    "K",
    "temperature",
    "humidity",
    "ph",
    "rainfall"
  ],
  "model_type": "LightGBM Classifier",
  "description": "Recommends crops based on soil nutrients and climate conditions"
}
```

**Example**:

```bash
curl http://localhost:8000/crop/health
```

---

### 2. Get Required Features

**Endpoint**: `GET /crop/features`

**Description**: Get detailed information about required input features

**Response**:

```json
{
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
    ...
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
```

---

### 3. Get Available Crops

**Endpoint**: `GET /crop/crops`

**Description**: Get list of all crops the model can recommend

**Response**:

```json
{
  "success": true,
  "total_crops": 22,
  "crops": [
    "apple",
    "banana",
    "blackgram",
    "chickpea",
    "coconut",
    "coffee",
    "cotton",
    "grapes",
    "jute",
    "kidneybeans",
    "lentil",
    "maize",
    "mango",
    "mothbeans",
    "mungbean",
    "muskmelon",
    "orange",
    "papaya",
    "pigeonpeas",
    "pomegranate",
    "rice",
    "watermelon"
  ]
}
```

---

### 4. Recommend Crop

**Endpoint**: `POST /crop/recommend`

**Description**: Get crop recommendation based on soil and climate parameters

**Request Body**:

```json
{
  "N": 90, // Nitrogen (kg/ha)
  "P": 42, // Phosphorus (kg/ha)
  "K": 43, // Potassium (kg/ha)
  "temperature": 20.87, // Temperature (°C)
  "humidity": 82.0, // Humidity (%)
  "ph": 6.5, // pH value
  "rainfall": 202.93 // Rainfall (mm)
}
```

**Response**:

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
    "K": 43,
    "temperature": 20.87,
    "humidity": 82.0,
    "ph": 6.5,
    "rainfall": 202.93
  }
}
```

**Example (curl)**:

```bash
curl -X POST "http://localhost:8000/crop/recommend" \
  -H "Content-Type: application/json" \
  -d '{
    "N": 90,
    "P": 42,
    "K": 43,
    "temperature": 20.87,
    "humidity": 82.0,
    "ph": 6.5,
    "rainfall": 202.93
  }'
```

**Example (Python)**:

```python
import requests

url = "http://localhost:8000/crop/recommend"
data = {
    "N": 90,
    "P": 42,
    "K": 43,
    "temperature": 20.87,
    "humidity": 82.0,
    "ph": 6.5,
    "rainfall": 202.93
}

response = requests.post(url, json=data)
result = response.json()

print(f"Recommended Crop: {result['recommended_crop']}")
print(f"Confidence: {result['confidence']:.2%}")
```

---

### 5. Get Top K Recommendations

**Endpoint**: `POST /crop/recommend/top-k?k=5`

**Description**: Get top K crop recommendations ranked by probability

**Query Parameters**:

- `k` (optional): Number of top recommendations (default: 3, max: 20)

**Request Body**: Same as `/crop/recommend`

**Response**:

```json
{
  "success": true,
  "top_recommendations": [
    {
      "rank": 1,
      "crop": "rice",
      "confidence": 0.95,
      "percentage": "95.00%"
    },
    {
      "rank": 2,
      "crop": "wheat",
      "confidence": 0.03,
      "percentage": "3.00%"
    },
    {
      "rank": 3,
      "crop": "maize",
      "confidence": 0.02,
      "percentage": "2.00%"
    }
  ],
  "input_features": { ... }
}
```

**Example**:

```bash
curl -X POST "http://localhost:8000/crop/recommend/top-k?k=5" \
  -H "Content-Type: application/json" \
  -d '{"N":90,"P":42,"K":43,"temperature":20.87,"humidity":82,"ph":6.5,"rainfall":202.93}'
```

---

### 6. Batch Recommendation

**Endpoint**: `POST /crop/recommend/batch`

**Description**: Get crop recommendations for multiple sets of parameters (max 50)

**Request Body**:

```json
[
  {
    "N": 90,
    "P": 42,
    "K": 43,
    "temperature": 20.87,
    "humidity": 82.0,
    "ph": 6.5,
    "rainfall": 202.93
  },
  {
    "N": 20,
    "P": 40,
    "K": 30,
    "temperature": 25.0,
    "humidity": 60.0,
    "ph": 7.0,
    "rainfall": 100.0
  }
]
```

**Response**:

```json
{
  "total_requests": 2,
  "successful": 2,
  "failed": 0,
  "results": [
    {
      "index": 0,
      "success": true,
      "recommended_crop": "rice",
      "confidence": 0.95,
      "all_crop_probabilities": { ... },
      "input_features": { ... }
    },
    {
      "index": 1,
      "success": true,
      "recommended_crop": "wheat",
      "confidence": 0.88,
      "all_crop_probabilities": { ... },
      "input_features": { ... }
    }
  ]
}
```

---

## Backward Compatibility

The old endpoint `/recommend-crop` is still available for backward compatibility:

**Endpoint**: `POST /recommend-crop`

**Request/Response**: Same as `/crop/recommend`

---

## Input Parameters Guide

### Nitrogen (N)

- **Unit**: kg/ha
- **Range**: 0+
- **Description**: Nitrogen content in soil. Essential for leaf growth and protein synthesis.
- **Typical Values**: 0-140 kg/ha

### Phosphorus (P)

- **Unit**: kg/ha
- **Range**: 0+
- **Description**: Phosphorus content in soil. Important for root development and flowering.
- **Typical Values**: 5-145 kg/ha

### Potassium (K)

- **Unit**: kg/ha
- **Range**: 0+
- **Description**: Potassium content in soil. Enhances overall plant health and disease resistance.
- **Typical Values**: 5-205 kg/ha

### Temperature

- **Unit**: °C
- **Range**: -50 to 60
- **Description**: Average temperature during growing season.
- **Typical Values**: 8-43°C

### Humidity

- **Unit**: %
- **Range**: 0 to 100
- **Description**: Relative humidity percentage.
- **Typical Values**: 14-100%

### pH

- **Unit**: pH scale
- **Range**: 0 to 14
- **Description**: Soil pH level (7 is neutral, <7 is acidic, >7 is alkaline).
- **Typical Values**: 3.5-10

### Rainfall

- **Unit**: mm
- **Range**: 0+
- **Description**: Average rainfall during growing season.
- **Typical Values**: 20-300 mm

---

## Example Use Cases

### 1. Rice-Friendly Conditions

```json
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

**Expected**: Rice (high confidence)

### 2. Wheat-Friendly Conditions

```json
{
  "N": 50,
  "P": 30,
  "K": 40,
  "temperature": 15.0,
  "humidity": 65.0,
  "ph": 7.0,
  "rainfall": 80.0
}
```

**Expected**: Wheat

### 3. Cotton-Friendly Conditions

```json
{
  "N": 120,
  "P": 60,
  "K": 50,
  "temperature": 30.0,
  "humidity": 60.0,
  "ph": 7.5,
  "rainfall": 100.0
}
```

**Expected**: Cotton

---

## Frontend Integration

### React Native Example

```typescript
const recommendCrop = async (soilData: any) => {
  try {
    const response = await fetch("http://localhost:8000/crop/recommend", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(soilData),
    });

    const result = await response.json();

    if (result.success) {
      console.log(`Recommended: ${result.recommended_crop}`);
      console.log(`Confidence: ${(result.confidence * 100).toFixed(1)}%`);
      return result;
    } else {
      console.error("Error:", result.error);
    }
  } catch (error) {
    console.error("Request failed:", error);
  }
};

// Usage
const soilData = {
  N: 90,
  P: 42,
  K: 43,
  temperature: 20.87,
  humidity: 82.0,
  ph: 6.5,
  rainfall: 202.93,
};

recommendCrop(soilData);
```

### JavaScript Example

```javascript
async function getCropRecommendation(params) {
  const response = await fetch("http://localhost:8000/crop/recommend", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(params),
  });

  const data = await response.json();
  return data;
}

// Get top 5 recommendations
async function getTop5Crops(params) {
  const response = await fetch(
    "http://localhost:8000/crop/recommend/top-k?k=5",
    {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(params),
    },
  );

  const data = await response.json();
  return data.top_recommendations;
}
```

---

## Testing

Run the test script:

```bash
cd backend
python test_crop_recommendation.py
```

Manual testing:

```bash
# Health check
curl http://localhost:8000/crop/health

# Get features
curl http://localhost:8000/crop/features

# Get available crops
curl http://localhost:8000/crop/crops

# Recommend crop
curl -X POST "http://localhost:8000/crop/recommend" \
  -H "Content-Type: application/json" \
  -d '{"N":90,"P":42,"K":43,"temperature":20.87,"humidity":82,"ph":6.5,"rainfall":202.93}'
```

---

## Error Handling

All endpoints return proper HTTP status codes:

- `200 OK`: Successful request
- `400 Bad Request`: Invalid input parameters
- `500 Internal Server Error`: Model error or server issue

**Error Response Format**:

```json
{
  "success": false,
  "error": "Error message describing what went wrong",
  "input_features": { ... }
}
```

---

## API Documentation

Interactive API documentation is available at:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

Both provide interactive testing interfaces for all endpoints.

---

## Performance

- **Model Loading**: ~1 second on startup
- **Prediction Time**: ~10-50ms per request
- **Batch Processing**: Up to 50 requests per batch
- **Memory Usage**: ~200 MB (model + dependencies)

---

## Model Training

The LightGBM model was trained on:

- **Dataset**: Crop Recommendation Dataset
- **Features**: 7 soil and climate parameters
- **Crops**: 22 different crop types
- **Training**: See `backend/ML/Notebooks/Crop_Recommendation.ipynb`

To retrain the model:

1. Open `Crop_Recommendation.ipynb`
2. Run all cells
3. Save the new model to `ML/Models/crop_recommendation_lgbm_model.joblib`
4. Restart the API server
