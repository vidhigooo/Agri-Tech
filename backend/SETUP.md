# Setup Guide - Agri-Tech Backend

Complete installation and configuration guide for the Agri-Tech FastAPI backend.

---

## 📋 Prerequisites

### Required Software

1. **Python 3.13** (or 3.10+)
   - Download: https://www.python.org/downloads/
   - Verify: `python --version`

2. **FFmpeg** (for Speech-to-Text)
   - **Windows (Chocolatey)**:
     ```powershell
     choco install ffmpeg
     ```
   - **Windows (Manual)**:
     1. Download from https://www.gyan.dev/ffmpeg/builds/
     2. Extract to `C:\ffmpeg`
     3. Add `C:\ffmpeg\bin` to System PATH
   - **Mac**:
     ```bash
     brew install ffmpeg
     ```
   - **Linux**:
     ```bash
     sudo apt install ffmpeg
     ```
   - Verify: `ffmpeg -version`

3. **Git** (for cloning repository)
   - Download: https://git-scm.com/downloads

---

## 🚀 Installation

### Step 1: Clone Repository

```bash
git clone https://github.com/Jitz10/Agri-Tech-hackathon.git
cd Agri-Tech-hackathon/backend
```

### Step 2: Create Virtual Environment (Recommended)

**Windows:**
```powershell
python -m venv venv
.\venv\Scripts\activate
```

**Mac/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

This will install:
- FastAPI and Uvicorn (web framework)
- TensorFlow (deep learning)
- LightGBM (crop recommendation)
- llama-cpp-python (LLM)
- OpenAI Whisper (STT)
- pyttsx3 (TTS)
- And all other required packages

**Installation time:** ~5-10 minutes depending on internet speed.

### Step 4: Configure API Keys (Optional)

#### OpenWeatherMap API Key

**Option 1: Environment Variable (Recommended)**
```bash
# Windows
set OPENWEATHERMAP_API_KEY=your_api_key_here

# Mac/Linux
export OPENWEATHERMAP_API_KEY=your_api_key_here
```

**Option 2: Edit config.py**
```python
# backend/config.py
API_KEY = "your_api_key_here"
```

**Get a free API key:**
1. Sign up at https://openweathermap.org/api
2. Get your API key from the dashboard

**Note:** A pre-configured key is already in the project for testing.

---

## ▶️ Running the Server

### Method 1: Using run_server.py (Recommended)

```bash
cd backend
python run_server.py
```

### Method 2: Using Uvicorn directly

```bash
cd backend
uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
```

### Method 3: With custom port

```bash
uvicorn api.main:app --host 0.0.0.0 --port 8001
```

---

## 🔄 First Run - Model Auto-Download

On first startup, the server will automatically download required models:

```
INFO:     Starting Agri-Tech Backend Server...
INFO:     Loading models...

🔍 Checking for Gemma LLM model...
Model not found at: ML\Models\gemma-3-270m-it.Q4_K_M.gguf

📥 Downloading Gemma model from Hugging Face...
Repository: Jiten1024/gemma-3-agritech-gguf
File: gemma-3-270m-it.Q4_K_M.gguf
Size: ~241 MB

Downloading: 100%|████████████████████| 241MB/241MB [02:15<00:00, 1.78MB/s]

✓ Model downloaded successfully!
Saved to: ML\Models\gemma-3-270m-it.Q4_K_M.gguf

🚀 Loading LLM model into memory...
✓ LLM model loaded successfully!

INFO:     Server started at http://0.0.0.0:8000
INFO:     API docs available at http://localhost:8000/docs
```

**Download time:** ~2-5 minutes (depends on internet speed)

**Note:** Models are downloaded only once. Subsequent starts are instant.

---

## ✅ Verify Installation

### 1. Check Server Health

```bash
curl http://localhost:8000/health
```

Expected response:
```json
{
  "status": "healthy",
  "model_loaded": true,
  "num_classes": 38
}
```

### 2. Open Interactive Docs

Visit in browser:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### 3. Run Test Scripts

```bash
# Test disease detection (need an image)
python tests/test_api.py path/to/plant_image.jpg

# Test crop recommendation
python tests/test_crop_recommendation.py

# Test LLM
python tests/test_llm_api.py

# Test STT (need an audio file)
python tests/test_stt.py path/to/audio.wav

# Test TTS
python tests/test_tts.py

# Test weather-crop API
python tests/test_weather_crop_api.py
```

---

## 🌐 Remote Access with Ngrok

### Install Ngrok

**Windows:**
```powershell
choco install ngrok
```

**Mac:**
```bash
brew install ngrok
```

**Manual:** Download from https://ngrok.com/download

### Setup Ngrok

1. **Sign up** at https://ngrok.com/ (free)
2. **Get auth token** from dashboard
3. **Configure:**
   ```bash
   ngrok config add-authtoken YOUR_TOKEN
   ```

### Start Tunnel

```bash
ngrok http 8000
```

You'll get a public URL like:
```
Forwarding: https://abc123.ngrok-free.app -> http://localhost:8000
```

Use this URL in your mobile app for remote testing!

### Automated Ngrok (PowerShell)

```powershell
# Run server with ngrok
.\setup_ngrok.ps1
```

---

## 🐳 Docker Setup (Optional)

### Create Dockerfile

```dockerfile
FROM python:3.13-slim

# Install FFmpeg
RUN apt-get update && apt-get install -y ffmpeg

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY . .

# Expose port
EXPOSE 8000

# Run server
CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Build and Run

```bash
# Build image
docker build -t agritech-backend .

# Run container
docker run -p 8000:8000 agritech-backend
```

---

## 📁 Directory Structure Setup

The project should have this structure:

```
backend/
├── api/                      # API modules
│   ├── main.py
│   ├── crop/
│   ├── disease/
│   ├── llm/
│   ├── stt/
│   ├── tts/
│   └── weather_crop/
├── ML/
│   ├── Models/               # Auto-downloaded models
│   │   ├── gemma-3-270m-it.Q4_K_M.gguf
│   │   ├── crop_recommendation_lgbm_model.joblib
│   │   └── efficientnetb3-Plant Village.h5
│   └── Notebooks/            # Training notebooks
├── tests/                    # Test scripts
├── assets/                   # Audio files
├── config.py                 # Configuration
├── requirements.txt          # Dependencies
└── run_server.py             # Startup script
```

**Note:** `ML/Models/` will be created automatically on first run.

---

## 🔧 Configuration Files

### config.py

```python
import os

# OpenWeatherMap API Configuration
API_KEY = os.getenv("OPENWEATHERMAP_API_KEY", "7be95151e31b7c6171285e298e5aa5f9")
BASE_URL = "https://api.openweathermap.org/data/2.5/weather"
```

### .gitignore

Models are excluded from Git:

```
# Models
*.gguf
*.joblib
*.keras
*.h5
*.tflite
ML/Models/

# Python
__pycache__/
*.pyc
venv/

# Environment
.env
```

---

## 🧪 Testing Guide

### Available Test Scripts

All tests are in `backend/tests/` directory:

1. **test_api.py** - Disease detection
2. **test_crop_api.py** - Crop recommendation
3. **test_crop_recommendation.py** - Detailed crop tests
4. **test_llm_api.py** - LLM generation
5. **test_llm_hindi.py** - LLM Hindi support
6. **test_stt.py** - Speech-to-text
7. **test_tts.py** - Text-to-speech
8. **test_weather_crop_api.py** - Weather-based crops
9. **test_conversation_context.py** - LLM context persistence
10. **test_disease_efficientnet.py** - EfficientNet model
11. **test_model_download.py** - Model download verification
12. **test_model_predictions.py** - Prediction accuracy

### Running All Tests

```bash
cd backend

# Run all tests in sequence
python tests/test_crop_recommendation.py
python tests/test_llm_api.py
python tests/test_weather_crop_api.py
python tests/test_tts.py
```

### Test with Browser

1. Start server: `python run_server.py`
2. Open: http://localhost:8000/docs
3. Try any endpoint interactively
4. Upload files, enter data, see responses

---

## 🐛 Troubleshooting

### Issue: Models not downloading

**Symptoms:**
- Error: "Failed to download model from Hugging Face"
- Timeout during download

**Solutions:**
1. Check internet connection
2. Verify Hugging Face is accessible: https://huggingface.co/
3. Try manual download:
   ```bash
   python tests/test_model_download.py
   ```
4. Check firewall/proxy settings
5. Ensure `ML/Models/` directory has write permissions

### Issue: FFmpeg not found

**Symptoms:**
- Error: "ffmpeg not found"
- STT endpoint fails

**Solutions:**
1. Install FFmpeg (see Prerequisites)
2. Add to PATH and restart terminal
3. Verify: `ffmpeg -version`
4. On Windows, restart PowerShell/CMD after PATH changes

### Issue: Port already in use

**Symptoms:**
- Error: "Address already in use"

**Solutions:**
```bash
# Use different port
uvicorn api.main:app --port 8001

# Or kill process on port 8000 (Windows)
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# Or kill process (Mac/Linux)
lsof -ti:8000 | xargs kill -9
```

### Issue: Import errors

**Symptoms:**
- ModuleNotFoundError

**Solutions:**
```bash
# Reinstall dependencies
pip install -r requirements.txt --upgrade

# Or specific package
pip install fastapi --upgrade
```

### Issue: TensorFlow errors

**Symptoms:**
- TensorFlow GPU warnings
- CUDA errors

**Solutions:**
- Ignore GPU warnings (CPU mode works fine)
- Or install TensorFlow GPU version:
  ```bash
  pip install tensorflow[and-cuda]
  ```

### Issue: pyttsx3 errors (Windows)

**Symptoms:**
- TTS fails on Windows

**Solutions:**
```bash
# Reinstall pywin32
pip uninstall pywin32 pypiwin32
pip install pywin32==305
python venv\Scripts\pywin32_postinstall.py -install
```

### Issue: LightGBM errors

**Symptoms:**
- Crop recommendation fails

**Solutions:**
```bash
# Reinstall LightGBM
pip uninstall lightgbm
pip install lightgbm --upgrade
```

### Issue: CORS errors from frontend

**Symptoms:**
- Browser blocks requests
- "No 'Access-Control-Allow-Origin' header"

**Solutions:**
- CORS is enabled by default in `api/main.py`
- If still issues, check frontend URL configuration
- Try ngrok tunnel for mobile testing

### Issue: Slow model loading

**Symptoms:**
- Server takes long to start

**Solutions:**
- First run downloads models (~241 MB) - this is normal
- Subsequent starts should be fast (< 10 seconds)
- If slow every time, check disk I/O
- Consider SSD for `ML/Models/` directory

---

## 🔄 Updating

### Pull Latest Changes

```bash
git pull origin main
```

### Update Dependencies

```bash
pip install -r requirements.txt --upgrade
```

### Clear Model Cache (if needed)

```bash
# Remove downloaded models
rm -rf ML/Models/*.gguf

# Restart server to re-download
python run_server.py
```

---

## 📊 Performance Optimization

### CPU Optimization

Edit `api/llm/service.py`:
```python
_llm_model = Llama(
    model_path=model_path,
    n_ctx=2048,
    n_threads=8,  # Increase for more CPU cores
    n_gpu_layers=0  # CPU-only mode
)
```

### Memory Optimization

- LLM model: ~512 MB RAM
- TensorFlow models: ~500 MB RAM
- Total: ~1-2 GB RAM required

### Reduce Model Size

Use smaller Gemma variant:
```python
# In api/llm/service.py
HF_MODEL_FILENAME = "gemma-2b-it.Q4_K_M.gguf"  # Smaller model
```

---

## 🔒 Production Checklist

- [ ] Set environment variables for API keys
- [ ] Configure reverse proxy (nginx)
- [ ] Enable HTTPS
- [ ] Add rate limiting
- [ ] Set up monitoring (logs)
- [ ] Configure firewall
- [ ] Use production ASGI server (gunicorn + uvicorn)
- [ ] Set up CI/CD pipeline
- [ ] Configure backup for models
- [ ] Add authentication if needed
- [ ] Set file upload limits
- [ ] Configure CORS for specific domains

---

## 📖 Additional Resources

- **FastAPI Docs**: https://fastapi.tiangolo.com/
- **Hugging Face**: https://huggingface.co/
- **Whisper**: https://github.com/openai/whisper
- **LightGBM**: https://lightgbm.readthedocs.io/
- **TensorFlow**: https://www.tensorflow.org/

---

## 🆘 Getting Help

### Check Logs

```bash
# View server logs
python run_server.py 2>&1 | tee server.log
```

### Enable Debug Mode

```bash
uvicorn api.main:app --reload --log-level debug
```

### Contact Support

- GitHub Issues: [Your Repo Issues]
- Documentation: [README.md](README.md)
- Test Examples: `backend/tests/`

---

## ✅ Setup Complete!

You should now have:
- ✓ Python environment configured
- ✓ All dependencies installed
- ✓ FFmpeg ready for STT
- ✓ Models auto-downloading
- ✓ Server running at http://localhost:8000
- ✓ API docs at http://localhost:8000/docs

**Next Steps:**
1. Test endpoints using Swagger UI
2. Run test scripts
3. Connect frontend application
4. Set up ngrok for mobile testing

---

**Happy Coding! 🌱**
