# Plant Disease Classifier - FastAPI Backend

Production-ready FastAPI backend for plant disease classification using deep learning.

## 📁 Project Structure

```
backend/
├── api/
│   ├── __init__.py
│   ├── main.py              # FastAPI application (entry point)
│   ├── inference.py         # Model loading and inference logic
│   └── schemas.py           # Pydantic models for API responses
├── ML/
│   ├── Models/
│   │   ├── plant_disease_model.keras    # Trained Keras model
│   │   ├── plant_disease_model.tflite   # TensorFlow Lite model
│   │   └── class_names.json             # List of disease classes
│   └── Notebooks/
│       └── Image_Classification.ipynb   # Training notebook (reference only)
├── test_api.py              # Test client for API verification
└── requirements.txt         # Python dependencies
```

## 🚀 Quick Start

### 1. Install Dependencies

```bash
cd backend
pip install -r requirements.txt
```

### 2. Ensure Model Files Exist

Make sure these files are in `backend/ML/Models/`:

- `plant_disease_model.keras`
- `class_names.json`

If `class_names.json` is missing, run:

```bash
cd ..
python create_class_names.py
```

> **Note:** The Gemma LLM model (`gemma-3-270m-it.Q4_K_M.gguf`) is **automatically downloaded** from Hugging Face when the server starts for the first time. See [MODEL_AUTO_DOWNLOAD.md](MODEL_AUTO_DOWNLOAD.md) for details.

### 3. Start the Server

From the `backend` directory:

```bash
uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
```

The server will start at: **http://localhost:8000**

### 4. Test the API

In a new terminal:

```bash
cd backend
python test_api.py path/to/test_image.jpg
```

Or test via curl:

```bash
curl -X POST "http://localhost:8000/predict" -F "file=@test_image.jpg"
```

## 📚 API Documentation

Once the server is running, visit:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 🔌 API Endpoints

### 1. Health Check

```
GET /health
```

**Response:**

```json
{
  "status": "healthy",
  "model_loaded": true,
  "num_classes": 38
}
```

### 2. Predict Disease

```
POST /predict
Content-Type: multipart/form-data
```

**Request:**

- `file`: Image file (JPEG, PNG, etc.)

**Response:**

```json
{
  "success": true,
  "predicted_class": "Tomato___Late_blight",
  "confidence": 0.9823,
  "all_class_probabilities": {
    "Tomato___Late_blight": 0.9823,
    "Tomato___Early_blight": 0.0123,
    "Potato___Late_blight": 0.0042,
    ...
  },
  "error": null
}
```

**Error Response:**

```json
{
  "success": false,
  "predicted_class": null,
  "confidence": null,
  "all_class_probabilities": null,
  "error": "Failed to open image: Invalid image format"
}
```

### 3. Get All Classes

```
GET /classes
```

**Response:**

```json
{
  "num_classes": 38,
  "classes": [
    "Apple___Apple_scab",
    "Apple___Black_rot",
    ...
  ]
}
```

## 🧪 Testing

### Using the Test Script

```bash
# Test with a specific image
python test_api.py path/to/image.jpg

# Test health check only (no image needed)
python test_api.py
```

### Using Python Requests

```python
import requests

# Health check
response = requests.get('http://localhost:8000/health')
print(response.json())

# Prediction
with open('test_image.jpg', 'rb') as f:
    files = {'file': f}
    response = requests.post('http://localhost:8000/predict', files=files)
    result = response.json()

print(f"Predicted: {result['predicted_class']}")
print(f"Confidence: {result['confidence']:.2%}")
```

### Using cURL

```bash
# Health check
curl http://localhost:8000/health

# Prediction
curl -X POST "http://localhost:8000/predict" \
     -F "file=@test_image.jpg"

# Get all classes
curl http://localhost:8000/classes
```

## 📱 React Native Integration

Example React Native code to call the API:

```javascript
async function predictDisease(imageUri) {
  const formData = new FormData();
  formData.append("file", {
    uri: imageUri,
    type: "image/jpeg",
    name: "plant_image.jpg",
  });

  try {
    const response = await fetch("http://YOUR_SERVER_IP:8000/predict", {
      method: "POST",
      body: formData,
      headers: {
        "Content-Type": "multipart/form-data",
      },
    });

    const result = await response.json();

    if (result.success) {
      console.log("Disease:", result.predicted_class);
      console.log("Confidence:", result.confidence);
    } else {
      console.error("Error:", result.error);
    }
  } catch (error) {
    console.error("Request failed:", error);
  }
}
```

**Important:** Replace `YOUR_SERVER_IP` with your actual server IP address (use `ipconfig` on Windows or `ifconfig` on Linux/Mac to find it).

## 🔧 Configuration

### Model Settings

Edit `backend/api/main.py`:

```python
# Change model paths
MODEL_DIR = os.path.join(os.path.dirname(__file__), "..", "ML", "Models")
MODEL_PATH = os.path.join(MODEL_DIR, "plant_disease_model.keras")
CLASS_NAMES_PATH = os.path.join(MODEL_DIR, "class_names.json")
```

### Server Settings

```bash
# Change port
uvicorn api.main:app --port 8080

# Enable HTTPS (requires SSL certificates)
uvicorn api.main:app --ssl-keyfile=key.pem --ssl-certfile=cert.pem

# Production mode (no auto-reload)
uvicorn api.main:app --host 0.0.0.0 --port 8000
```

### CORS Settings

For production, update allowed origins in `backend/api/main.py`:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://yourfrontend.com"],  # Specific domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

## 📊 Model Information

- **Architecture:** MobileNetV2 (transfer learning)
- **Input Size:** 224×224 pixels
- **Preprocessing:** MobileNetV2 standard preprocessing (scales to [-1, 1])
- **Output:** Softmax probabilities for all disease classes
- **Trained on:** PlantVillage dataset

## 🐛 Troubleshooting

### Model file not found

```
ERROR: Model file not found at backend/ML/Models/plant_disease_model.keras
```

**Solution:** Ensure the model file exists. If you trained the model in Google Colab, download it to the correct location.

### Class names file missing

```
WARNING: Class names file not found
```

**Solution:** Run the class names extraction script:

```bash
python create_class_names.py
```

Or create it manually based on your dataset classes.

### Port already in use

```
ERROR: [Errno 48] Address already in use
```

**Solution:** Kill the process using port 8000:

```bash
# Windows
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# Linux/Mac
lsof -ti:8000 | xargs kill -9
```

Or use a different port:

```bash
uvicorn api.main:app --port 8001
```

### TensorFlow warnings

TensorFlow may show warnings about CPU optimizations. These are informational and can be ignored. To suppress them:

```python
import os
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'
```

## 📈 Performance Tips

1. **Model Loading:** The model is loaded once on server startup and reused across requests (efficient).

2. **Batch Processing:** For processing multiple images, consider implementing a batch endpoint.

3. **Caching:** Consider adding Redis for caching frequently predicted images.

4. **Async Processing:** For long-running tasks, implement background task processing with Celery.

5. **Production Deployment:**
   - Use Gunicorn with Uvicorn workers for production
   - Deploy behind Nginx reverse proxy
   - Enable HTTPS
   - Add rate limiting
   - Implement authentication if needed

## 🚢 Production Deployment

### Using Gunicorn + Uvicorn

```bash
pip install gunicorn
gunicorn api.main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

### Using Docker

```dockerfile
FROM python:3.10-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

## 📝 License

[Your License Here]

## 👥 Contributors

[Your Name/Team]

---

**Need help?** Check the API documentation at http://localhost:8000/docs
