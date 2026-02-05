# Quick Start Cheatsheet

## 🚀 Get Running in 3 Steps

### Step 1: Setup (One-time)
```bash
cd Agri-Tech-hackathon/backend
pip install -r requirements.txt
python ../create_class_names.py
```

### Step 2: Start Server
```bash
python run_server.py
```

### Step 3: Test
```bash
python test_api.py path/to/image.jpg
```

---

## 📋 Essential Commands

### Start Server
```bash
# Easy way
python run_server.py

# Direct way
uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
```

### Test API
```bash
# With test script
python test_api.py image.jpg

# With curl
curl -X POST "http://localhost:8000/predict" -F "file=@image.jpg"

# Health check
curl http://localhost:8000/health
```

### View Docs
Open browser: http://localhost:8000/docs

---

## 🔍 Quick Checks

✅ **Model exists?**
```bash
dir ML\Models\plant_disease_model.keras  # Windows
ls ML/Models/plant_disease_model.keras   # Linux/Mac
```

✅ **Class names exist?**
```bash
dir ML\Models\class_names.json  # Windows
ls ML/Models/class_names.json   # Linux/Mac
```

✅ **Dependencies installed?**
```bash
pip list | findstr fastapi  # Windows
pip list | grep fastapi     # Linux/Mac
```

---

## 🌐 URLs

| What | URL |
|------|-----|
| API Root | http://localhost:8000 |
| Swagger Docs | http://localhost:8000/docs |
| ReDoc | http://localhost:8000/redoc |
| Health Check | http://localhost:8000/health |
| Predict | http://localhost:8000/predict (POST) |
| Classes | http://localhost:8000/classes |

---

## 🐛 Quick Fixes

**Port in use?**
```bash
uvicorn api.main:app --port 8001
```

**Model not found?**
- Check file exists in `backend/ML/Models/`
- Check filename is exactly `plant_disease_model.keras`

**Class names missing?**
```bash
python ../create_class_names.py
# or
python ../sample_class_names.py
```

**Import errors?**
```bash
pip install -r requirements.txt
```

---

## 📱 React Native Integration

```javascript
// In your React Native app
const predictDisease = async (imageUri) => {
  const formData = new FormData();
  formData.append('file', {
    uri: imageUri,
    type: 'image/jpeg',
    name: 'plant.jpg'
  });

  const response = await fetch('http://YOUR_IP:8000/predict', {
    method: 'POST',
    body: formData
  });

  return await response.json();
};
```

**Find your IP:**
```bash
ipconfig           # Windows
ifconfig           # Linux/Mac
```

---

## 📊 Response Format

```json
{
  "success": true,
  "predicted_class": "Tomato___Late_blight",
  "confidence": 0.98,
  "all_class_probabilities": { ... },
  "error": null
}
```

---

## 📖 More Info

- Full Docs: [backend/README.md](backend/README.md)
- Setup Guide: [SETUP_GUIDE.md](SETUP_GUIDE.md)
- Summary: [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md)

---

**Need help?** Check http://localhost:8000/docs when server is running!
