# Agri-Tech Backend API

Production-ready FastAPI backend for agricultural intelligence featuring plant disease detection, crop recommendation, LLM-powered chat, and weather-based insights.

---

## 🌟 Features

### 1. **Plant Disease Detection**
- EfficientNetB3 model with 99.30% accuracy
- Supports 15 disease classes across Tomato, Potato & Pepper
- Real-time image classification

### 2. **Crop Recommendation**
- LightGBM ML model for intelligent crop suggestions
- Based on soil nutrients (N, P, K) and climate conditions
- Confidence scoring for each recommendation

### 3. **Weather-Based Crop Insights**
- Real-time weather data from OpenWeatherMap
- Climate-based crop suitability analysis
- Regional crop recommendations

### 4. **Conversational AI (LLM)**
- Gemma-3-270m model for agricultural queries
- Offline inference (no API keys needed)
- Supports both text and voice inputs
- Conversation context management (512 token window)
- City-specific crop knowledge for Indian regions

### 5. **Speech Services**
- **STT (Speech-to-Text)**: Whisper model for audio transcription
- **TTS (Text-to-Speech)**: pyttsx3 for offline voice synthesis
- Supports English and Hindi

---

## 📁 Project Structure

```
backend/
├── api/
│   ├── main.py                  # FastAPI application entry point
│   ├── inference.py             # Plant disease model inference
│   ├── schemas.py               # Base Pydantic schemas
│   ├── crop/                    # Crop recommendation module
│   │   ├── router.py
│   │   └── schemas.py
│   ├── disease/                 # Disease detection module
│   │   ├── router.py
│   │   └── disease_efficientnet.py
│   ├── llm/                     # Language model module
│   │   ├── router.py
│   │   ├── schemas.py
│   │   └── service.py
│   ├── stt/                     # Speech-to-text module
│   │   ├── router.py
│   │   ├── schemas.py
│   │   └── service.py
│   ├── tts/                     # Text-to-speech module
│   │   ├── router.py
│   │   ├── schemas.py
│   │   └── service.py
│   └── weather_crop/            # Weather-based crop module
│       ├── router.py
│       ├── schemas.py
│       ├── service.py
│       ├── weather.py
│       ├── recommender.py
│       ├── regions.py
│       ├── crops.py
│       └── crop_database.csv
├── ML/
│   ├── Models/                  # AI models (auto-downloaded)
│   │   ├── gemma-3-270m-it.Q4_K_M.gguf          # LLM model
│   │   ├── crop_recommendation_lgbm_model.joblib # Crop ML model
│   │   └── efficientnetb3-Plant Village.h5      # Disease model
│   └── Notebooks/               # Training notebooks (reference)
├── tests/                       # All test files
├── assets/                      # Audio files
├── config.py                    # Configuration (API keys)
├── requirements.txt             # Python dependencies
└── run_server.py                # Server startup script
```

---

## 🚀 Quick Start

See [SETUP.md](SETUP.md) for detailed installation instructions.

**TL;DR:**
```bash
cd backend
pip install -r requirements.txt
python run_server.py
```

Server starts at: **http://localhost:8000**

---

## 📚 API Documentation

### Interactive Docs
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

---

## 🔌 API Endpoints

### **Health Check**
```
GET /health
```
Returns server health and model status.

---

### **Plant Disease Detection**

#### `POST /predict`
Detect plant diseases from images.

**Request:** Form-data with `file` (image)

**Response:**
```json
{
  "success": true,
  "predicted_class": "Tomato__Late_blight",
  "confidence": 0.98,
  "top_3_predictions": [...]
}
```

#### `GET /classes`
Get all supported disease classes.

---

### **Crop Recommendation**

#### `POST /crop/recommend`
Get crop recommendations based on soil and climate.

**Request:**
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

**Response:**
```json
{
  "success": true,
  "recommended_crop": "rice",
  "confidence": 0.95,
  "all_probabilities": {...}
}
```

#### `GET /crop/health`
Check crop recommendation service status.

#### `GET /crop/features`
Get required input features and their descriptions.

#### `GET /crop/crops`
Get list of all supported crops.

---

### **Weather-Based Crop Recommendation**

#### `POST /weather-crop/recommend`
Get crop recommendations based on current weather.

**Request (City):**
```json
{
  "city": "Mumbai,IN",
  "top_n": 5
}
```

**Request (Coordinates):**
```json
{
  "latitude": 19.07,
  "longitude": 72.88,
  "top_n": 5
}
```

**Response:**
```json
{
  "success": true,
  "weather": {
    "temperature": 28.5,
    "humidity": 75,
    "rainfall_mm": 0
  },
  "climate_classification": "tropical",
  "recommendations": [
    {
      "crop": "Rice",
      "suitability_score": 95,
      "reason": "Excellent match for hot, humid conditions"
    }
  ]
}
```

#### `GET /weather-crop/health`
Check weather-crop service status.

---

### **LLM (Conversational AI)**

#### `POST /llm/generate`
Generate AI responses for agricultural queries.

**Request (Text):**
```bash
curl -X POST "http://localhost:8000/llm/generate" \
  -F "text=What crops grow in Nashik?" \
  -F "max_tokens=256" \
  -F "temperature=0.7"
```

**Request (Voice):**
```bash
curl -X POST "http://localhost:8000/llm/generate" \
  -F "audio=@recording.wav" \
  -F "max_tokens=300"
```

**Response:**
```json
{
  "success": true,
  "text": "Nashik is famous for grapes, onions, and pomegranates...",
  "tokens_generated": 45,
  "finish_reason": "stop",
  "input_type": "text"
}
```

**Features:**
- Supports text and voice input
- Conversation context (512 tokens)
- System prompts
- Temperature and token control

#### `POST /llm/generate-text`
JSON-based text-only endpoint.

**Request:**
```json
{
  "text": "What are the benefits of organic farming?",
  "max_tokens": 512,
  "temperature": 0.7,
  "session_id": "user123"
}
```

---

### **Speech-to-Text (STT)**

#### `POST /stt/transcribe`
Transcribe audio to text.

**Request:** Form-data with `audio` file (mp3, wav, m4a, etc.)

**Response:**
```json
{
  "success": true,
  "transcript": "What crops should I grow in summer?",
  "language": "en"
}
```

**Supported formats:** mp3, wav, m4a, flac, ogg, webm  
**Max file size:** 25MB

---

### **Text-to-Speech (TTS)**

#### `POST /tts/speak`
Convert text to speech.

**Request:**
```json
{
  "text": "Welcome to Agri-Tech assistant",
  "language": "en"
}
```

**Response:**
```json
{
  "success": true,
  "audio_base64": "UklGRiQAAABXQVZFZm10...",
  "format": "wav",
  "language": "en"
}
```

**Supported languages:** `en` (English), `hi` (Hindi)

---

## 🤖 Model Information

### 1. **Plant Disease Detection**
- **Model**: EfficientNetB3
- **Accuracy**: 99.30%
- **Input**: 224x224 RGB images
- **Classes**: 15 diseases across 3 crops

### 2. **Crop Recommendation**
- **Model**: LightGBM Classifier
- **Features**: N, P, K, temp, humidity, pH, rainfall
- **Crops**: 22+ crop types

### 3. **LLM (Gemma-3)**
- **Model**: gemma-3-270m-it (GGUF quantized)
- **Size**: ~241 MB
- **Context**: 2048 tokens
- **Special**: City-crop knowledge for Indian agriculture

### 4. **Speech-to-Text**
- **Model**: OpenAI Whisper (base)
- **Language**: Multilingual

### 5. **Text-to-Speech**
- **Engine**: pyttsx3 (offline)
- **Voices**: System TTS engines

---

## 🔄 Model Auto-Download

Models are automatically downloaded from Hugging Face on first run:

```
🔍 Checking for Gemma model...
📥 Downloading from Hugging Face...
✓ Model downloaded successfully!
🚀 Loading model...
✓ Server ready!
```

**Repository**: `Jiten1024/gemma-3-agritech-gguf`

No manual downloads required! Models are stored in `ML/Models/` and excluded from Git.

---

## 🏗️ Architecture

### Three-Tier Design
```
Router (HTTP) → Service (Logic) → Schema (Validation)
```

- **Router**: API endpoints and request handling
- **Service**: Business logic and model inference
- **Schema**: Data validation with Pydantic

### Startup Flow
```
1. FastAPI application starts
2. Models auto-download (if missing)
3. Models load into memory
4. Routes register
5. Server ready for requests
```

---

## 🌐 Integration with Frontend

### React Native / Mobile Apps
- **Base URL**: `http://localhost:8000` (local) or ngrok tunnel
- **CORS**: Enabled for all origins
- **Error Handling**: All endpoints return JSON with `success` field
- **No HTML errors**: Consistent JSON responses

### Ngrok Tunnel
```bash
ngrok http 8000
```

Update frontend to use ngrok URL for remote testing.

---

## 📊 Conversation Context (LLM)

The LLM maintains conversation history with a 512-token sliding window:

```python
# User sends message with session_id
{
  "text": "What is NPK?",
  "session_id": "user123"
}

# Next message remembers context
{
  "text": "How do I test it?",
  "session_id": "user123"  # Remembers "NPK"
}
```

Context automatically cleared when exceeding 512 tokens.

---

## 🔧 Configuration

### OpenWeatherMap API
Edit `backend/config.py`:
```python
API_KEY = "your_api_key_here"
```

Or set environment variable:
```bash
export OPENWEATHERMAP_API_KEY="your_key"
```

**Current key**: Pre-configured and active.

---

## 🧪 Testing

All test files are in `backend/tests/`:

```bash
# Test disease detection
python tests/test_api.py path/to/image.jpg

# Test crop recommendation
python tests/test_crop_recommendation.py

# Test LLM
python tests/test_llm_api.py

# Test STT
python tests/test_stt.py path/to/audio.wav

# Test TTS
python tests/test_tts.py

# Test weather-crop
python tests/test_weather_crop_api.py
```

---

## 📝 API Response Format

All endpoints follow consistent JSON structure:

**Success:**
```json
{
  "success": true,
  "data": {...},
  "message": "Optional message"
}
```

**Error:**
```json
{
  "success": false,
  "error": "Error description"
}
```

No HTML error pages - perfect for mobile apps!

---

## 🚨 Troubleshooting

### Models not downloading?
- Check internet connection
- Verify Hugging Face is accessible
- Check `ML/Models/` permissions

### FFmpeg not found?
- Install FFmpeg for STT: `choco install ffmpeg` (Windows)
- Add to PATH and restart terminal

### Port already in use?
```bash
uvicorn api.main:app --port 8001
```

### CORS errors?
CORS is enabled by default. Check frontend URL configuration.

---

## 🔒 Security Notes

- **API Keys**: Store in environment variables for production
- **File Uploads**: Max 25MB for audio, validated formats
- **Rate Limiting**: Consider adding for production
- **Authentication**: Not implemented (add JWT if needed)

---

## 📦 Dependencies

Key packages:
- `fastapi` - Web framework
- `tensorflow` - Deep learning
- `lightgbm` - Crop recommendation
- `llama-cpp-python` - LLM inference
- `openai-whisper` - Speech recognition
- `pyttsx3` - Text-to-speech
- `requests` - HTTP client
- `pandas` - Data processing

See [requirements.txt](requirements.txt) for complete list.

---

## 🎯 Production Deployment

### Docker (Recommended)
```dockerfile
FROM python:3.13-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Environment Variables
```bash
OPENWEATHERMAP_API_KEY=your_key
MODEL_PATH=ML/Models/
```

### Reverse Proxy
Configure nginx or similar for production endpoints.

---

## 📄 License

[Your License Here]

---

## 👥 Contributors

[Your Team Here]

---

## 🆘 Support

For issues or questions:
- Check [SETUP.md](SETUP.md) for installation help
- Review API docs at `/docs`
- Check test files in `tests/` for examples

---

**Built with ❤️ for Indian Agriculture**
